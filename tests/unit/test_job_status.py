from __future__ import annotations

from news_automation.core.job_status import (
    ALLOWED_TRANSITIONS,
    TERMINAL_STATES,
    JobStatus,
    can_transition,
)


def test_exact_set_of_states():
    assert [s.value for s in JobStatus] == [
        "discovered",
        "researching",
        "scripting",
        "voiceover",
        "editing",
        "quality_check",
        "awaiting_approval",
        "approved",
        "rejected",
        "completed",
        "failed",
    ]


def test_every_state_has_transition_rules():
    assert set(ALLOWED_TRANSITIONS) == set(JobStatus)


def test_terminal_states():
    assert TERMINAL_STATES == {JobStatus.COMPLETED, JobStatus.REJECTED}


def test_approval_only_reachable_from_awaiting_approval():
    for source, targets in ALLOWED_TRANSITIONS.items():
        if JobStatus.APPROVED in targets:
            assert source is JobStatus.AWAITING_APPROVAL


def test_completed_only_reachable_from_approved():
    sources = [s for s, targets in ALLOWED_TRANSITIONS.items() if JobStatus.COMPLETED in targets]
    assert sources == [JobStatus.APPROVED]


def test_cannot_skip_quality_check_or_approval():
    assert not can_transition(JobStatus.EDITING, JobStatus.AWAITING_APPROVAL)
    assert not can_transition(JobStatus.QUALITY_CHECK, JobStatus.APPROVED)
    assert not can_transition(JobStatus.QUALITY_CHECK, JobStatus.COMPLETED)


def test_qc_can_send_back_to_editing():
    assert can_transition(JobStatus.QUALITY_CHECK, JobStatus.EDITING)
