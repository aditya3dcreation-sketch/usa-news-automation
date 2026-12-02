"""ORM models. Importing this package registers every table on ``Base.metadata``."""

from news_automation.storage.models.video_job import JobStatusChange, VideoJob

__all__ = ["JobStatusChange", "VideoJob"]
