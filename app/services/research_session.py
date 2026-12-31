import logging
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.models.research_session import ResearchSession, ResearchStatus
from app.schemas.research_session import ResearchSessionCreate

logger = logging.getLogger(__name__)


async def create_research_session(
    db: AsyncSession, payload: ResearchSessionCreate
) -> ResearchSession:
    research_session = ResearchSession(question=payload.question)

    db.add(research_session)

    await db.commit()

    await db.refresh(research_session)

    logger.info("Research session created | session_id=%s", research_session.id)

    return research_session


async def get_all_research_sessions(db: AsyncSession) -> list[ResearchSession]:
    results = await db.execute(
        select(ResearchSession).order_by(ResearchSession.created_at.desc())
    )

    return results.scalars().all()


async def get_research_session_by_id(
    db: AsyncSession, session_id: UUID
) -> ResearchSession:
    result = await db.execute(
        select(ResearchSession).where(ResearchSession.id == session_id)
    )

    research_session = result.scalar_one_or_none()

    if research_session is None:
        raise AppError(
            message="Research session not found",
            status_code=404,
            error_code="RESEARCH_SESSION_NOT_FOUND",
        )

    return research_session


async def update_research_session_status(
    db: AsyncSession, session_id: UUID, status: ResearchStatus
) -> ResearchSession:
    research_session = await get_research_session_by_id(db=db, session_id=session_id)

    research_session.status = status

    if status == ResearchStatus.COMPLETED:
        research_session.completed_at = datetime.now(timezone.utc)
    else:
        research_session.completed_at = None

    await db.commit()

    await db.refresh(research_session)

    logger.info(
        "Research session status updated | session_id=%s | status=%s",
        session_id,
        status,
    )

    return research_session
