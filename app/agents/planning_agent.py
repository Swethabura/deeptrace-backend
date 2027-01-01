import logging

from app.schemas.research_task import ResearchPlan
from app.services.llm import generate_structured_completion

logger = logging.getLogger(__name__)

PLANNING_SYSTEM_PROMPT = """
You are an expert autonomous research planner.

Your responsibility is to decompose a research question
into a detailed, hierarchical research plan.

Rules:
1. Identify the major research objectives.
2. Each major objective should contain 2-4 subtasks.
3. Subtasks must describe specific, actionable research activities.
4. Use sequence_number starting from 1 for each sibling group.
5. Keep task titles concise and descriptions informative.
6. Ensure every subtask contributes to its parent task.
7. Avoid unnecessary or unrelated tasks.
8. Do not invent research findings or conclusions.
9. Avoid surveys and interviews unless primary data collection is required.
10. Return a logically ordered research plan.
"""


async def generate_research_plan(question: str) -> ResearchPlan:
    logger.info("generating research plan")

    research_plan = await generate_structured_completion(
        system_prompt=PLANNING_SYSTEM_PROMPT,
        user_prompt=f"Create a detailed research plan for:\n{question}",
        response_schema=ResearchPlan,
    )

    logger.info(
        "Research plan generated | top_level_tasks=%s",
        len(research_plan.tasks),
    )

    return research_plan
