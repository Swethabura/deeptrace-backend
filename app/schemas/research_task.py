import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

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


class PlannedTask(BaseModel):
    title: str = Field(min_length=5, max_length=300)
    description: str = Field(min_length=10)
    sequence_number: int = Field(ge=1)
    subtasks: list["PlannedTask"] = Field(default_factory=list)



class ResearchPlan(BaseModel):
    tasks: list[PlannedTask] = Field(min_length=2)

    @model_validator(mode="after")
    def validate_research_plan(self):
        def check_tasks(
            tasks: list[PlannedTask],
            require_subtasks: bool = False,
        ) -> None:
            sequence_numbers = [task.sequence_number for task in tasks]

            if sorted(sequence_numbers) != list(range(1, len(tasks) + 1)):
                raise ValueError(
                    "Task sequence numbers must start at 1 "
                    "and be consecutive among siblings"
                )

            if require_subtasks and not 2 <= len(tasks) <= 4:
                raise ValueError(
                    "Every top-level task must contain 2-4 subtasks"
                )

            for task in tasks:
                if task.subtasks:
                    check_tasks(task.subtasks)

        check_tasks(self.tasks, require_subtasks=True)

        return self
