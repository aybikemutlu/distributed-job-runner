from datetime import datetime
from uuid import uuid4
from enum import Enum as PyEnum

from sqlalchemy import Column, String, DateTime, JSON, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class RunStatus(str, PyEnum):
    queued = "queued"
    running = "running"
    success = "success"
    failed  = "failed"

class RunType(str, PyEnum):
    command = "command"
    crawl   = "crawl"

class JobRun(Base):
    __tablename__ = "job_runs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    type: Mapped[RunType] = mapped_column(Enum(RunType), nullable=False)
    status: Mapped[RunStatus] = mapped_column(Enum(RunStatus), default=RunStatus.queued, nullable=False)

    input_json  = Column(JSON, nullable=True)   # ör: {"command": "..."}
    result_json = Column(JSON, nullable=True)   # ör: {"stdout": "...", "exit_code": 0}

    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    queued_at:   Mapped[datetime]      = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    started_at:  Mapped[datetime | None] = mapped_column(DateTime)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)

