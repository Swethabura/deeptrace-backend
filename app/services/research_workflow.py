import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.planning_agent import generate_research_plan
from app.models.research_session import ResearchSession, ResearchStatus
from app.schemas.research_session import ResearchSessionCreate
from app.services.research_session import create_research_session
from app.services.research_task import persist_research_plan

logger = logging.getLogger(__name__)


async def start_research_workflow(
    db: AsyncSession,
    payload: ResearchSessionCreate
) -> ResearchSession:
    
    research_session = await create_research_session(
        db=db,
        payload=payload
    )
    
    try:
        research_session.status = ResearchStatus.PLANNING
        await db.commit()
        
        research_plan = await generate_research_plan(
            question=research_session.question
        )
        
        await persist_research_plan(
            db=db,
            session_id=research_session.id,
            research_plan=research_plan
        )
        
        await db.refresh(research_session)
        
        return research_session
    
    except Exception:
        await db.rollback()
        
        research_session.status = ResearchStatus.FAILED
        await db.commit()
        
        logger.exception(
            "Research workflow failed | session_id=%s",
            research_session.id,
        )
        
        raise