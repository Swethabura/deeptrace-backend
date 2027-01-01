import logging

from ollama import AsyncClient
from pydantic import BaseModel

from app.core.config import get_settings
from app.schemas.research_task import ResearchPlan

logger = logging.getLogger(__name__)

settings = get_settings()

ollama_client = AsyncClient(host=settings.LLM_BASE_URL)


async def generate_completion(system_prompt: str, user_prompt: str) -> str:
    try:
        response = await ollama_client.chat(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        content = response.message.content

        logger.info("LLM completion generated | model=%s", settings.LLM_MODEL)

        return content
    except Exception:
        logger.exception("LLM completion failed")
        raise


async def generate_structured_completion(
    system_prompt: str, user_prompt: str, response_schema: type[BaseModel]
) -> BaseModel:

    try:
        response = await ollama_client.chat(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            format=response_schema.model_json_schema(),
        )

        content = response.message.content
        
        # print("content-> ", content)

        validated_response = response_schema.model_validate_json(content)

        logger.info(
            "Structured LLM completion generated | model=%s",
            settings.LLM_MODEL,
        )

        return validated_response

    except Exception:
        logger.exception("Structured LLM completion failed")
        raise
