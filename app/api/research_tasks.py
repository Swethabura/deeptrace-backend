from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.responses import success_response
from app.schemas.research_task import (
    ResearchTaskCreate,
    ResearchTaskResponse,
    ResearchTaskTreeResponse,
    ResearchTaskStatusUpdate
)
from app.services.research_task import (
    create_research_task,
    get_research_tasks_by_session,
    update_research_task_status,
)

router = APIRouter(
    prefix="/api/research-tasks",
    tags=["Research Tasks"],
)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_task(payload: ResearchTaskCreate, db: AsyncSession = Depends(get_db)):
    research_task = await create_research_task(db=db, payload=payload)

    response_data = ResearchTaskResponse.model_validate(research_task).model_dump(
        mode="json"
    )

    return success_response(
        message="Research task created successfully", data=response_data
    )


@router.get("")
async def list_research_tasks(session_id: UUID, db: AsyncSession = Depends(get_db)):
    research_tasks = await get_research_tasks_by_session(db=db, session_id=session_id)

    response_data = [
        ResearchTaskTreeResponse.model_validate(task).model_dump(mode="json")
        for task in research_tasks
    ]

    return success_response(
        message="Research tasks retrieved successfully", data=response_data
    )


@router.patch("/{task_id}/status")
async def update_task_status(
    task_id: UUID,
    payload: ResearchTaskStatusUpdate,
    db: AsyncSession = Depends(get_db)
):
    research_task = await update_research_task_status(
        db=db,
        task_id=task_id,
        status=payload.status
    )
    
    response_data = ResearchTaskResponse.model_validate(research_task).model_dump(mode="json")
    
    return success_response(
        message="Research task status updated successfully",
        data=response_data
    )