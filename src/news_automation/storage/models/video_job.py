"""Video job table and its status-change audit trail."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from news_automation.core.job_status import JobStatus
from news_automation.storage.database import Base


def utcnow() -> datetime:
    return datetime.now(UTC)


_status_column_type = Enum(
    JobStatus,
    name="job_status",
    native_enum=False,
    length=32,
    validate_strings=True,
    values_callable=lambda enum: [member.value for member in enum],
)


class VideoJob(Base):
    __tablename__ = "video_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(300))
    source_url: Mapped[str | None] = mapped_column(String(2048), default=None)
    video_format: Mapped[str] = mapped_column(String(16), default="shorts")
    status: Mapped[JobStatus] = mapped_column(
        _status_column_type, default=JobStatus.DISCOVERED, index=True
    )
    error_message: Mapped[str | None] = mapped_column(Text, default=None)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    history: Mapped[list[JobStatusChange]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
        order_by="JobStatusChange.id",
    )

    def __repr__(self) -> str:
        return f"<VideoJob id={self.id} status={self.status.value!r} title={self.title!r}>"


class JobStatusChange(Base):
    """One row per status change: who moved the job, from what, to what, and why."""

    __tablename__ = "job_status_changes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(
        ForeignKey("video_jobs.id", ondelete="CASCADE"), index=True
    )
    from_status: Mapped[JobStatus | None] = mapped_column(_status_column_type, default=None)
    to_status: Mapped[JobStatus] = mapped_column(_status_column_type)
    actor: Mapped[str] = mapped_column(String(100))
    note: Mapped[str | None] = mapped_column(Text, default=None)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    job: Mapped[VideoJob] = relationship(back_populates="history")
