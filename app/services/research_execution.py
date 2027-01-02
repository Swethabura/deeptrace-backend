from datetime import datetime, timezone
import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppError
from app.models.research_session import ResearchSession, ResearchStatus
from app.models.research_task import ResearchTask, TaskStatus
from app.services.research_task import set_task_status

logger = logging.getLogger(__name__)


async def load_research_tasks(db: AsyncSession, session_id: UUID) -> list[ResearchTask]:
    result = await db.execute(
        select(ResearchTask)
        .where(
            ResearchTask.session_id == session_id,
            ResearchTask.parent_task_id.is_(None),
        )
        .options(
            selectinload(ResearchTask.subtasks).selectinload(ResearchTask.subtasks)
        )
        .order_by(ResearchTask.sequence_number)
    )

    return list(result.scalars().all())


async def execute_research_task(db: AsyncSession, research_task: ResearchTask) -> None:

    try:
        await set_task_status(
            db=db, research_task=research_task, status=TaskStatus.RUNNING
        )

        await db.commit()

        if research_task.subtasks:
            for subtask in research_task.subtasks:
                await execute_research_task(
                    db=db,
                    research_task=subtask,
                )
        else:
            logger.info(
                "Executing leaf research task | task_id=%s | title=%s",
                research_task.id,
                research_task.title,
            )

        await set_task_status(
            db=db, research_task=research_task, status=TaskStatus.COMPLETED
        )
        await db.commit()

    except Exception:
        await db.rollback()

        await set_task_status(
            db=db, research_task=research_task, status=TaskStatus.FAILED
        )

        await db.commit()

        logger.exception(
            "Research task execution failed | task_id=%s",
            research_task.id,
        )
        raise


async def execute_research_session(
    db: AsyncSession, session_id: UUID
) -> ResearchSession:
    result = await db.execute(
        select(ResearchSession).where(ResearchSession.id == session_id)
    )

    research_session = result.scalar_one_or_none()

    if research_session is None:
        raise AppError(
            message="Research session not found",
            error_code="RESEARCH_SESSION_NOT_FOUND",
            status_code=404,
        )

    if research_session.status != ResearchStatus.PLANNING:
        raise AppError(
            message="Research session is not ready for execution",
            error_code="RESEARCH_SESSION_NOT_READY",
            status_code=400,
        )

    try:
        research_tasks = await load_research_tasks(db=db, session_id=session_id)

        if not research_tasks:
            raise AppError(
                message="No research tasks found for this session",
                error_code="RESEARCH_TASKS_NOT_FOUND",
                status_code=400,
            )

        research_session.status = ResearchStatus.RESEARCHING
        await db.commit()

        logger.info(
            "Research session execution started | session_id=%s",
            session_id,
        )

        for research_task in research_tasks:
            await execute_research_task(
                db=db,
                research_task=research_task,
            )

        research_session.status = ResearchStatus.COMPLETED
        research_session.completed_at = datetime.now(timezone.utc)

        await db.commit()

        logger.info(
            "Research session execution completed | session_id=%s",
            session_id,
        )

        return research_session

    except Exception:
        await db.rollback()

        research_session.status = ResearchStatus.FAILED
        await db.commit()

        logger.exception(
            "Research session execution failed | session_id=%s",
            session_id,
        )

        raise
