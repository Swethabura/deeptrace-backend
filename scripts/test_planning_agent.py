import asyncio

from app.agents.planning_agent import generate_research_plan


async def main():
    plan = await generate_research_plan(
        question="How is artificial intelligence transforming healthcare?"
    )
    
    print(plan.model_dump_json(indent=2))
    

if __name__== "__main__":
    asyncio.run(main())