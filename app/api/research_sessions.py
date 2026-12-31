from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.responses import success_response
from app.schemas.research_session import (
    ResearchSessionCreate,
    ResearchSessionResponse,
    ResearchSessionStatusUpdate,
)
from app.services.research_session import (
    create_research_session,
    get_all_research_sessions,
    get_research_session_by_id,
    update_research_session_status,
)

router = APIRouter(prefix="/api/research-sessions", tags=["Research Sessions"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_session(
    payload: ResearchSessionCreate, db: AsyncSession = Depends(get_db)
):
    research_session = await create_research_session(payload=payload, db=db)

    response_data = ResearchSessionResponse.model_validate(
        research_session,
    ).model_dump(mode="json")

    return success_response(
        message="Research session created successfully", data=response_data
    )


@router.get("")
async def list_research_sessions(db: AsyncSession = Depends(get_db)):
    research_sessions = await get_all_research_sessions(db=db)

    response_data = [
        ResearchSessionResponse.model_validate(session).model_dump(mode="json")
        for session in research_sessions
    ]

    return success_response(
        message="Research sessions retrieved successfully", data=response_data
    )


@router.get("/{session_id}")
async def retrieve_research_session(
    session_id: UUID, db: AsyncSession = Depends(get_db)
):
    research_session = await get_research_session_by_id(session_id=session_id, db=db)

    response_data = ResearchSessionResponse.model_validate(research_session).model_dump(
        mode="json"
    )

    return success_response(
        message="Research session retrieved successfully", data=response_data
    )


@router.patch("/{session_id}/status")
async def update_session_status(
    session_id: UUID,
    payload: ResearchSessionStatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    research_session = await update_research_session_status(
        db=db, session_id=session_id, status=payload.status
    )

    response_data = ResearchSessionResponse.model_validate(research_session).model_dump(
        mode="json"
    )

    return success_response(
        message="Research session status updated successfully", data=response_data
    )
