import asyncio

from pydantic import ValidationError

from app.schemas.research_task import ResearchPlan, PlannedTask
from app.services.llm import generate_structured_completion

system_prompt = """
You are an expert autonomous research planner.

Your responsibility is to decompose a research question
into a detailed, hierarchical research plan.

Rules:

1. Identify the major research objectives.
2. Each major objective must contain 2-4 subtasks.
3. Subtasks must describe specific, actionable research activities.
4. Use sequence_number starting from 1 for each sibling group.
5. Keep task titles concise and descriptions informative.
6. Ensure every subtask directly contributes to its parent task.
7. Avoid unnecessary or unrelated tasks.
8. Do not invent research findings or conclusions.
9. Do not propose surveys or interviews unless the research
   question specifically requires primary data collection.
10. Return a logically ordered research plan.
"""


async def main():
    research_plan = await generate_structured_completion(
        system_prompt=system_prompt,
        user_prompt=(
            "Create a research plan for: "
            "How is artificial intelligence transforming healthcare?"
        ),
        response_schema=ResearchPlan
    )
    
    try:
        ResearchPlan(
            tasks=[
            PlannedTask(
                title="Task A",
                description="First task description",
                sequence_number=1,
            ),
            PlannedTask(
                title="Task B",
                description="Second task description",
                sequence_number=1,
            ),
        ]
        )
    except ValidationError as exc:
        print("Validation correctly rejected duplicate sequence numbers:")
        print(exc)
    
    print(research_plan.model_dump_json(indent=2))
    

if __name__=="__main__":
    asyncio.run(main())