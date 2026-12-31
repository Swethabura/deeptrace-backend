import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.research_task import TaskStatus


class ResearchTaskCreate(BaseModel):
    session_id: uuid.UUID
    parent_task_id: uuid.UUID | None = None

    title: str = Field(min_length=3, max_length=300)
    description: str = Field(min_length=10)

    sequence_number: int = Field(ge=1)


class ResearchTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    session_id: uuid.UUID
    parent_task_id: uuid.UUID | None
    title: str
    description: str
    status: TaskStatus
    sequence_number: int
    created_at: datetime
    updated_at: datetime


class ResearchTaskTreeResponse(ResearchTaskResponse):
    subtasks: list["ResearchTaskTreeResponse"] = Field(default_factory=list)
    

class ResearchTaskStatusUpdate(BaseModel):
    status: TaskStatus