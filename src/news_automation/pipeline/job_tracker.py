"""Create video jobs and move them through their lifecycle safely.

Every status change is validated against ``ALLOWED_TRANSITIONS`` and recorded
in ``job_status_changes``. Approval and rejection require a named human
reviewer; the automated pipeline (``SYSTEM_ACTOR``) can never approve its own
output.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from news_automation.core.job_status import (
    HUMAN_ONLY_STATES,
    SYSTEM_ACTOR,
    JobStatus,
    can_transition,
)
from news_automation.storage.models import JobStatusChange, VideoJob

VIDEO_FORMATS = frozenset({"shorts", "longform"})


class JobTrackingError(Exception):
    """Base class for job tracking errors."""


class JobNotFoundError(JobTrackingError):
    pass


class InvalidTransitionError(JobTrackingError):
    pass


class HumanApprovalRequiredError(JobTrackingError):
    pass


class JobTracker:
    """Job tracking operations bound to one SQLAlchemy session.

    The caller owns the transaction (commit/rollback), e.g. via ``session_scope``.
    """

    def __init__(self, session: Session) -> None:
        self.session = session

    def create_job(
        self,
        title: str,
        *,
        source_url: str | None = None,
        video_format: str = "shorts",
        actor: str = SYSTEM_ACTOR,
    ) -> VideoJob:
        title = title.strip()
        if not title:
            raise ValueError("title must not be empty")
        if video_format not in VIDEO_FORMATS:
            raise ValueError(f"video_format must be one of {sorted(VIDEO_FORMATS)}")

        job = VideoJob(
            title=title,
            source_url=source_url,
            video_format=video_format,
            status=JobStatus.DISCOVERED,
        )
        job.history.append(
            JobStatusChange(from_status=None, to_status=JobStatus.DISCOVERED, actor=actor)
        )
        self.session.add(job)
        self.session.flush()
        return job

    def get_job(self, job_id: int) -> VideoJob:
        job = self.session.get(VideoJob, job_id)
        if job is None:
            raise JobNotFoundError(f"video job {job_id} not found")
        return job

    def list_jobs(self, status: JobStatus | None = None) -> list[VideoJob]:
        stmt = select(VideoJob).order_by(VideoJob.id)
        if status is not None:
            stmt = stmt.where(VideoJob.status == JobStatus(status))
        return list(self.session.scalars(stmt))

    def transition(
        self,
        job_id: int,
        new_status: JobStatus | str,
        *,
        actor: str = SYSTEM_ACTOR,
        note: str | None = None,
    ) -> VideoJob:
        new_status = JobStatus(new_status)
        actor = actor.strip()
        if not actor:
            raise ValueError("actor must not be empty")

        job = self.get_job(job_id)
        current = job.status

        if not can_transition(current, new_status):
            raise InvalidTransitionError(
                f"job {job_id}: cannot move from {current.value!r} to {new_status.value!r}"
            )
        if new_status in HUMAN_ONLY_STATES and actor.lower() == SYSTEM_ACTOR:
            raise HumanApprovalRequiredError(
                f"job {job_id}: {new_status.value!r} must be decided by a named human reviewer"
            )

        job.status = new_status
        if new_status is not JobStatus.FAILED:
            job.error_message = None
        job.history.append(
            JobStatusChange(from_status=current, to_status=new_status, actor=actor, note=note)
        )
        self.session.flush()
        return job

    def mark_failed(self, job_id: int, error: str, *, actor: str = SYSTEM_ACTOR) -> VideoJob:
        job = self.transition(job_id, JobStatus.FAILED, actor=actor, note=error)
        job.error_message = error
        self.session.flush()
        return job

    def approve(self, job_id: int, *, reviewer: str, note: str | None = None) -> VideoJob:
        return self.transition(job_id, JobStatus.APPROVED, actor=reviewer, note=note)

    def reject(self, job_id: int, *, reviewer: str, reason: str) -> VideoJob:
        if not reason.strip():
            raise ValueError("a rejection reason is required")
        return self.transition(job_id, JobStatus.REJECTED, actor=reviewer, note=reason)
