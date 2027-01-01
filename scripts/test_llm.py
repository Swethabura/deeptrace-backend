import asyncio

from app.services.llm import generate_completion


async def main():
    response = await generate_completion(
        system_prompt="You are a helpful research assistant.",
        user_prompt="Explain what an AI research agent does in two sentences."
    )
    
    print(response)
    
if __name__== "__main__":
    asyncio.run(main())