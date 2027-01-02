import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.research_session import ResearchStatus
from app.schemas.research_task import ResearchTaskTreeResponse


class ResearchSessionCreate(BaseModel):
    question: str = Field(
        min_length=10,
        max_length=2000
    )
    
class ResearchSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    question: str
    status: ResearchStatus
    created_at: datetime
    completed_at: datetime | None
    
class ResearchSessionStatusUpdate(BaseModel):
    status: ResearchStatus
    
    
class ResearchWorkflowResponse(ResearchSessionResponse):
    tasks: list[ResearchTaskTreeResponse] = Field(default_factory=list)