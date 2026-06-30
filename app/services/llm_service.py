"""LLM service for interacting with OpenAI/Azure OpenAI."""
import logging
from typing import Optional, Dict, Any
from openai import AsyncOpenAI, AzureAsyncOpenAI
from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class LLMService:
    """Service for LLM interactions."""
    
    def __init__(self):
        """Initialize LLM client."""
        if settings.AZURE_OPENAI_ENDPOINT:
            self.client = AzureAsyncOpenAI(
                api_key=settings.AZURE_OPENAI_API_KEY,
                api_version="2024-02-15-preview",
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
            )
            self.deployment_name = settings.AZURE_OPENAI_DEPLOYMENT_NAME or settings.LLM_MODEL
        else:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.deployment_name = settings.LLM_MODEL
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Generate text using LLM."""
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = await self.client.chat.completions.create(
                model=self.deployment_name,
                messages=messages,
                temperature=temperature or settings.LLM_TEMPERATURE,
                max_tokens=max_tokens or settings.LLM_MAX_TOKENS,
                **kwargs
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise
    
    async def generate_with_functions(
        self,
        prompt: str,
        functions: list[Dict[str, Any]],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate with function calling support."""
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = await self.client.chat.completions.create(
                model=self.deployment_name,
                messages=messages,
                functions=functions,
                function_call="auto",
                **kwargs
            )
            
            message = response.choices[0].message
            if message.function_call:
                return {
                    "function_name": message.function_call.name,
                    "arguments": message.function_call.arguments
                }
            else:
                return {"content": message.content}
        except Exception as e:
            logger.error(f"LLM function calling failed: {e}")
            raise


# Singleton instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get LLM service instance."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
