from abc import ABC, abstractmethod
from app.schemas.chat import ChatMessage

from groq import Groq, APIConnectionError, RateLimitError
from groq import InternalServerError, APIError

from app.config import LLM_PROVIDER, GROQ_API_KEY, LLM_MODEL,MAX_INPUT_TOKENS, MAX_OUTPUT_TOKENS
from app.services.token_budget import count_tokens, trim_history



class ProviderUnavailableError(Exception):
    pass


class ProviderRequestError(Exception):
    pass

class InputBudgetExceededError(Exception):
    pass


class LLMProvider(ABC):

    @abstractmethod
    def generate(
        self,
        prompt: str,
        history: list[ChatMessage] | None = None
    ) -> str:
        pass    


class MockProvider(LLMProvider):

    def generate(
        self,
        prompt: str,
        history: list[ChatMessage] | None = None
    ) -> str:

        if prompt == "__simulate_failure__":
            raise ProviderUnavailableError(
                "Simulated provider outage"
            )

        return f"Mock response: {prompt}"


class GroqProvider(LLMProvider):

    def __init__(self):

        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing")

        self.client = Groq(
            api_key=GROQ_API_KEY,
            timeout=30.0,
            max_retries=0
        )

    def generate(
        self,
        prompt: str,
        history: list[ChatMessage] | None = None
    ) -> str:
        system_prompt = "You are ENOS.AI, a helpful personal assistant."

        available_tokens = (
            MAX_INPUT_TOKENS - count_tokens(system_prompt) - count_tokens(prompt) - 100
        )

        if available_tokens < 0:
            raise InputBudgetExceededError("Input token budget exceeded")

        selected_history = trim_history(
            history or [],
            available_tokens
        )

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]
        for message in selected_history:

            messages.append({
                "role": message.role,
                "content": message.content
            })

        messages.append({
            "role": "user",
            "content": prompt
        })
            
        try:
            response = self.client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                max_completion_tokens=MAX_OUTPUT_TOKENS
            )

            content = response.choices[0].message.content

            if not content:
                raise ProviderRequestError("Empty LLM response")

            return content

        except (APIConnectionError, RateLimitError, InternalServerError) as exc:
            raise ProviderUnavailableError(
                "Groq is temporarily unavailable"
            ) from exc

        except APIError as exc:
            raise ProviderRequestError(
                "Groq request failed"
            ) from exc


def get_provider() -> LLMProvider:

    if LLM_PROVIDER == "mock":
        return MockProvider()

    if LLM_PROVIDER == "groq":
        return GroqProvider()

    raise ValueError(f"Unsupported provider: {LLM_PROVIDER}")