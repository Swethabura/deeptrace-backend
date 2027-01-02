import logging
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.models import ResearchSession, ResearchTask
from app.schemas.research_task import (
    PlannedTask,
    ResearchPlan,
    ResearchTaskCreate,
    ResearchTaskResponse,
    TaskStatus,
)

logger = logging.getLogger(__name__)


async def create_research_task(
    db: AsyncSession, payload: ResearchTaskCreate
) -> ResearchTask:

    # Validate research session
    session_result = await db.execute(
        select(ResearchSession).where(ResearchSession.id == payload.session_id)
    )

    research_session = session_result.scalar_one_or_none()

    if research_session is None:
        raise AppError(
            message="Research session not found",
            error_code="RESEARCH_SESSION_NOT_FOUND",
            status_code=404,
        )

    # Validate parent task, if provided
    if payload.parent_task_id is not None:
        parent_result = await db.execute(
            select(ResearchTask).where(ResearchTask.id == payload.parent_task_id)
        )

        parent_task = parent_result.scalar_one_or_none()

        if parent_task is None:
            raise AppError(
                message="Parent research task not found",
                error_code="PARENT_TASK_NOT_FOUND",
                status_code=404,
            )

        if parent_task.session_id != payload.session_id:
            raise AppError(
                message="Parent task belongs to a different research session",
                error_code="INVALID_PARENT_TASK",
                status_code=400,
            )

    research_task = ResearchTask(
        session_id=payload.session_id,
        parent_task_id=payload.parent_task_id,
        title=payload.title,
        description=payload.description,
        sequence_number=payload.sequence_number,
    )

    db.add(research_task)

    await db.commit()
    await db.refresh(research_task)

    logger.info(
        "Research task created | task_id=%s | session_id=%s",
        research_task.id,
        research_task.session_id,
    )

    return research_task


async def get_research_tasks_by_session(
    db: AsyncSession, session_id: UUID
) -> list[ResearchTask]:

    # Verify research session exists
    session_result = await db.execute(
        select(ResearchTask).where(ResearchTask.session_id == session_id)
    )

    research_session = session_result.scalars().all()

    if research_session is None:
        raise AppError(
            message="Research session not found",
            error_code="RESEARCH_SESSION_NOT_FOUND",
            status_code=404,
        )

    # Retrieve tasks belonging to the session
    result = await db.execute(
        select(ResearchTask)
        .where(ResearchTask.session_id == session_id)
        .order_by(ResearchTask.sequence_number.asc())
    )

    research_tasks = list(result.scalars().all())

    # Convert each task into a dictionary and prepare its subtasks list
    tasks_by_id = {
        task.id: {
            **ResearchTaskResponse.model_validate(task).model_dump(),
            "subtasks": [],
        }
        for task in research_tasks
    }

    root_tasks = []

    # Build the hierarchy
    for task in research_tasks:
        current_task = tasks_by_id[task.id]

        if task.parent_task_id is None:
            root_tasks.append(current_task)
        else:
            parent_task = tasks_by_id.get(task.parent_task_id)

            if parent_task is not None:
                parent_task["subtasks"].append(current_task)

    return root_tasks


async def update_research_task_status(
    db: AsyncSession, task_id: UUID, status: TaskStatus
) -> ResearchTask:
    result = await db.execute(select(ResearchTask).where(ResearchTask.id == task_id))

    research_task = result.scalar_one_or_none()

    if research_task is None:
        raise AppError(
            message="Research task not found",
            error_code="RESEARCH_TASK_NOT_FOUND",
            status_code=404,
        )

    research_task.status = status

    await db.commit()
    await db.refresh(research_task)

    logger.info(
        "Research task status updated | task_id=%s | status=%s", task_id, status.value
    )

    return research_task


async def persist_planned_task(
    db: AsyncSession,
    session_id: UUID,
    planned_task: PlannedTask,
    parent_task_id: UUID | None = None,
) -> ResearchTask:

    research_task = ResearchTask(
        session_id=session_id,
        parent_task_id=parent_task_id,
        title=planned_task.title,
        description=planned_task.description,
        sequence_number=planned_task.sequence_number,
    )

    db.add(research_task)
    db.flush()

    for subtask in planned_task.subtasks:
        await persist_planned_task(
            db=db,
            session_id=session_id,
            planned_task=subtask,
            parent_task_id=research_task.id,
        )

    return research_task


async def persist_research_plan(
    db: AsyncSession, session_id: UUID, research_plan: ResearchPlan
) -> list[ResearchTask]:

    try:
        root_tasks = []

        for planned_task in research_plan.tasks:
            root_task = await persist_planned_task(
                db=db, session_id=session_id, planned_task=planned_task
            )

            root_tasks.append(root_task)

        await db.commit()

        logger.info(
            "Research plan persisted | session_id=%s | root_tasks=%s",
            session_id,
            len(root_tasks),
        )

        return root_tasks

    except Exception:
        await db.rollback()
        logger.exception(
            "Failed to persist research plan | session_id=%s",
            session_id,
        )
        raise


async def set_task_status(
    db: AsyncSession,
    research_task: ResearchTask,
    status: TaskStatus
)-> ResearchTask:
    
    research_task.status = status
    
    await db.flush()
    
    logger.info(
        "Research task status changed | task_id=%s | status=%s",
        research_task.id,
        status.value
    )
    
    return research_task