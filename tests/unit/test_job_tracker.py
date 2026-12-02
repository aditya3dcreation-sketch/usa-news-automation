from __future__ import annotations

import pytest

from news_automation.core.job_status import SYSTEM_ACTOR, JobStatus
from news_automation.pipeline.job_tracker import (
    HumanApprovalRequiredError,
    InvalidTransitionError,
    JobNotFoundError,
    JobTracker,
)
from news_automation.storage.database import (
    create_db_engine,
    init_db,
    make_session_factory,
    session_scope,
)

PIPELINE_TO_REVIEW = [
    JobStatus.RESEARCHING,
    JobStatus.SCRIPTING,
    JobStatus.VOICEOVER,
    JobStatus.EDITING,
    JobStatus.QUALITY_CHECK,
    JobStatus.AWAITING_APPROVAL,
]


def advance_to_review(tracker: JobTracker, job_id: int) -> None:
    for status in PIPELINE_TO_REVIEW:
        tracker.transition(job_id, status)


def test_create_job_starts_discovered(session):
    job = JobTracker(session).create_job(
        "  Senate passes budget bill ", source_url="https://x.test"
    )
    assert job.id is not None
    assert job.title == "Senate passes budget bill"
    assert job.status is JobStatus.DISCOVERED
    assert job.video_format == "shorts"
    assert len(job.history) == 1
    assert job.history[0].from_status is None
    assert job.history[0].to_status is JobStatus.DISCOVERED


@pytest.mark.parametrize(("title", "fmt"), [("", "shorts"), ("   ", "shorts"), ("Ok", "tiktok")])
def test_create_job_validates_input(session, title, fmt):
    with pytest.raises(ValueError):
        JobTracker(session).create_job(title, video_format=fmt)


def test_full_happy_path_records_history(session):
    tracker = JobTracker(session)
    job = tracker.create_job("Hurricane update", video_format="longform")
    advance_to_review(tracker, job.id)
    tracker.approve(job.id, reviewer="editor@newsroom", note="Looks good")
    tracker.transition(job.id, JobStatus.COMPLETED)

    job = tracker.get_job(job.id)
    assert job.status is JobStatus.COMPLETED
    assert [h.to_status for h in job.history] == [
        JobStatus.DISCOVERED,
        *PIPELINE_TO_REVIEW,
        JobStatus.APPROVED,
        JobStatus.COMPLETED,
    ]
    approval = job.history[-2]
    assert approval.actor == "editor@newsroom"
    assert approval.from_status is JobStatus.AWAITING_APPROVAL
    assert approval.note == "Looks good"


def test_invalid_transition_is_rejected_and_state_unchanged(session):
    tracker = JobTracker(session)
    job = tracker.create_job("Story")
    with pytest.raises(InvalidTransitionError):
        tracker.transition(job.id, JobStatus.AWAITING_APPROVAL)
    assert tracker.get_job(job.id).status is JobStatus.DISCOVERED
    assert len(tracker.get_job(job.id).history) == 1


def test_cannot_complete_without_approval(session):
    tracker = JobTracker(session)
    job = tracker.create_job("Story")
    advance_to_review(tracker, job.id)
    with pytest.raises(InvalidTransitionError):
        tracker.transition(job.id, JobStatus.COMPLETED)


@pytest.mark.parametrize("actor", [SYSTEM_ACTOR, "SYSTEM", " system "])
def test_pipeline_cannot_approve_its_own_work(session, actor):
    tracker = JobTracker(session)
    job = tracker.create_job("Story")
    advance_to_review(tracker, job.id)
    with pytest.raises(HumanApprovalRequiredError):
        tracker.transition(job.id, JobStatus.APPROVED, actor=actor)
    with pytest.raises(HumanApprovalRequiredError):
        tracker.transition(job.id, JobStatus.REJECTED, actor=actor)
    assert tracker.get_job(job.id).status is JobStatus.AWAITING_APPROVAL


def test_reject_requires_reason_and_is_final(session):
    tracker = JobTracker(session)
    job = tracker.create_job("Story")
    advance_to_review(tracker, job.id)
    with pytest.raises(ValueError):
        tracker.reject(job.id, reviewer="editor", reason="  ")
    tracker.reject(job.id, reviewer="editor", reason="Unverified claim in paragraph 2")
    assert tracker.get_job(job.id).status is JobStatus.REJECTED
    with pytest.raises(InvalidTransitionError):
        tracker.transition(job.id, JobStatus.DISCOVERED)


def test_mark_failed_stores_error_and_retry_clears_it(session):
    tracker = JobTracker(session)
    job = tracker.create_job("Story")
    tracker.transition(job.id, JobStatus.RESEARCHING)
    tracker.mark_failed(job.id, "RSS feed timed out")
    job = tracker.get_job(job.id)
    assert job.status is JobStatus.FAILED
    assert job.error_message == "RSS feed timed out"

    tracker.transition(job.id, JobStatus.DISCOVERED, note="retry")
    assert tracker.get_job(job.id).error_message is None


def test_qc_can_send_job_back_to_editing(session):
    tracker = JobTracker(session)
    job = tracker.create_job("Story")
    for status in PIPELINE_TO_REVIEW[:5]:
        tracker.transition(job.id, status)
    tracker.transition(job.id, JobStatus.EDITING, note="audio clipping")
    assert tracker.get_job(job.id).status is JobStatus.EDITING


def test_list_jobs_filters_by_status(session):
    tracker = JobTracker(session)
    a = tracker.create_job("A")
    tracker.create_job("B")
    tracker.transition(a.id, "researching")  # plain strings are accepted
    assert [j.title for j in tracker.list_jobs()] == ["A", "B"]
    assert [j.title for j in tracker.list_jobs(JobStatus.RESEARCHING)] == ["A"]
    assert [j.title for j in tracker.list_jobs("discovered")] == ["B"]


def test_unknown_status_and_missing_job(session):
    tracker = JobTracker(session)
    job = tracker.create_job("Story")
    with pytest.raises(ValueError):
        tracker.transition(job.id, "published")
    with pytest.raises(JobNotFoundError):
        tracker.get_job(9999)
    with pytest.raises(ValueError):
        tracker.transition(job.id, JobStatus.RESEARCHING, actor="  ")


def test_jobs_persist_across_sessions(db_url):
    engine = create_db_engine(db_url)
    init_db(engine)
    factory = make_session_factory(engine)

    with session_scope(factory) as s:
        job_id = JobTracker(s).create_job("Persisted story").id
        JobTracker(s).transition(job_id, JobStatus.RESEARCHING)

    with session_scope(factory) as s:
        job = JobTracker(s).get_job(job_id)
        assert job.status is JobStatus.RESEARCHING
        assert len(job.history) == 2
    engine.dispose()


def test_session_scope_rolls_back_on_error(db_url):
    engine = create_db_engine(db_url)
    init_db(engine)
    factory = make_session_factory(engine)

    with pytest.raises(RuntimeError), session_scope(factory) as s:
        JobTracker(s).create_job("Should not be saved")
        raise RuntimeError("boom")

    with session_scope(factory) as s:
        assert JobTracker(s).list_jobs() == []
    engine.dispose()
