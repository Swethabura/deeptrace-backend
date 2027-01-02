from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.responses import success_response
from app.schemas.research_session import (
    ResearchSessionCreate,
    ResearchSessionResponse,
    ResearchWorkflowResponse,
)
from app.schemas.research_task import ResearchTaskTreeResponse
from app.services.research_task import get_research_tasks_by_session
from app.services.research_workflow import start_research_workflow

router = APIRouter(
    prefix="/api/research-workflows",
    tags=["Research Workflows"]
)

@router.post("")
async def start_workflow(
    payload: ResearchSessionCreate,
    db: AsyncSession = Depends(get_db)
):
    
    research_session = await start_research_workflow(
        db=db,
        payload=payload
    )
    
    research_tasks = await get_research_tasks_by_session(
        db=db,
        session_id=research_session.id
    )
    
    response_data = ResearchWorkflowResponse(
        **ResearchSessionResponse.model_validate(
            research_session
        ).model_dump(),
        tasks=[
            ResearchTaskTreeResponse.model_validate(task)
            for task in research_tasks 
        ]
    )
    
    return success_response(
        message="Research workflow started successfully",
        data=response_data.model_dump(mode="json")
    )