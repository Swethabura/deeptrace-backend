from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.research_session import ResearchSession


class TaskStatus(str, enum.Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    
class ResearchTask(Base):
    __tablename__ = "research_tasks"
    
    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("research_session.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    parent_task_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("research_tasks.id", ondelete="CASCADE"),
        nullable=True
    )
    
    title: Mapped[str] = mapped_column(
        String(300),
        nullable=False
    )
    
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    
    status: Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, name="research_task_status"),
        default=TaskStatus.PENDING,
        nullable=False
    )
    
    sequence_number: Mapped[int] = mapped_column(
        nullable=False
    )
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    
    session: Mapped["ResearchSession"] = relationship(
        back_populates="tasks"
    )
    
    parent: Mapped["ResearchTask | None"] = relationship(
        back_populates="subtasks",
        remote_side="ResearchTask.id"
    )
    
    subtasks: Mapped[list["ResearchTask"]] = relationship(
        back_populates="parent"
    )