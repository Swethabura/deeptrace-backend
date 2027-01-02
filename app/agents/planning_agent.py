import logging

from pydantic import ValidationError

from app.schemas.research_task import ResearchPlan
from app.services.llm import generate_structured_completion

logger = logging.getLogger(__name__)

MAX_PLANNING_ATTEMPTS = 3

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
    logger.info("Generating research plan")

    user_prompt = f"Create a detailed hierarchical research plan for:\n{question}"

    for attempt in range(1, MAX_PLANNING_ATTEMPTS + 1):
        try:
            research_plan = await generate_structured_completion(
                system_prompt=PLANNING_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                response_schema=ResearchPlan,
            )

            logger.info(
                "Research plan generated | top_level_tasks=%s",
                len(research_plan.tasks),
            )

            return research_plan

        except ValidationError as exc:
            logger.warning(
                "Research plan validation failed | attempt=%s/%s | errors=%s",
                attempt,
                MAX_PLANNING_ATTEMPTS,
                exc.errors(),
            )

            if attempt == MAX_PLANNING_ATTEMPTS:
                logger.error("Research planning failed after maximum attempts")
                raise

            user_prompt = (
                f"Your previous research plan was invalid.\n\n"
                f"Validation errors:\n{exc}\n\n"
                f"Correct the plan for this research question:\n"
                f"{question}\n\n"
                "Important requirements:\n"
                "- Include atleast 2 top-level tasks.\n"
                "- Every top-level task must contain 2-4 nested subtasks.\n"
                "- Put subtasks inside the parent's subtasks array.\n"
                "- Never represent subtasks as separate top-level tasks.\n"
                "- Sequence numbers must start at 1 and be consecutive "
                "among siblings.\n"
                "- Do not use titles such as Task 1.1 as a substitute "
                "for actual nesting.\n"
                "Return a completely corrected research plan."
            )

    raise RuntimeError("Research planning failed unexpectedly")
