"""LLM Client for interfacing with various LLM providers."""

from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from src.config import settings


class LLMProvider(str, Enum):
    """Supported LLM providers."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    LOCAL = "local"


class LLMMessage(BaseModel):
    """A message in the LLM conversation."""

    role: str  # "system", "user", "assistant"
    content: str


class LLMResponse(BaseModel):
    """Response from an LLM."""

    content: str
    provider: str
    model: str
    tokens_used: Optional[int] = None
    metadata: Dict[str, Any] = {}


class LLMClient:
    """Client for interacting with various LLM providers.

    This class provides a unified interface for calling different LLM providers
    (OpenAI, Anthropic, Google, etc.) with consistent error handling and response
    formatting.
    """

    def __init__(
        self,
        provider: LLMProvider = LLMProvider.OPENAI,
        model: Optional[str] = None,
        temperature: float = 0.7,
    ) -> None:
        """Initialize the LLM client.

        Args:
            provider: The LLM provider to use
            model: The specific model to use (defaults to provider's default)
            temperature: Sampling temperature (0.0 to 2.0)
        """
        self.provider = provider
        self.temperature = temperature
        self._client: Optional[Any] = None

        # Set default model based on provider
        if model is None:
            model_map = {
                LLMProvider.OPENAI: "gpt-4-turbo-preview",
                LLMProvider.ANTHROPIC: "claude-3-sonnet-20240229",
                LLMProvider.GOOGLE: "gemini-pro",
            }
            self.model = model_map.get(provider, "gpt-4-turbo-preview")
        else:
            self.model = model

        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the provider-specific client."""
        if self.provider == LLMProvider.OPENAI:
            if not settings.openai_api_key:
                raise ValueError("OpenAI API key not configured")
            try:
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(api_key=settings.openai_api_key)
            except ImportError:
                raise ImportError("openai package not installed")

        elif self.provider == LLMProvider.ANTHROPIC:
            if not settings.anthropic_api_key:
                raise ValueError("Anthropic API key not configured")
            try:
                from anthropic import AsyncAnthropic
                self._client = AsyncAnthropic(api_key=settings.anthropic_api_key)
            except ImportError:
                raise ImportError("anthropic package not installed")

        elif self.provider == LLMProvider.GOOGLE:
            if not settings.google_api_key:
                raise ValueError("Google API key not configured")
            # TODO: Initialize Google client

    async def complete(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int] = None,
        **kwargs: Any,
    ) -> LLMResponse:
        """Generate a completion from the LLM.

        Args:
            messages: List of conversation messages
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific parameters

        Returns:
            LLM response
        """
        if self.provider == LLMProvider.OPENAI:
            return await self._complete_openai(messages, max_tokens, **kwargs)
        elif self.provider == LLMProvider.ANTHROPIC:
            return await self._complete_anthropic(messages, max_tokens, **kwargs)
        elif self.provider == LLMProvider.GOOGLE:
            return await self._complete_google(messages, max_tokens, **kwargs)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    async def _complete_openai(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int],
        **kwargs: Any,
    ) -> LLMResponse:
        """Complete using OpenAI API."""
        response = await self._client.chat.completions.create(
            model=self.model,
            messages=[{"role": m.role, "content": m.content} for m in messages],
            temperature=self.temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

        return LLMResponse(
            content=response.choices[0].message.content,
            provider=self.provider.value,
            model=self.model,
            tokens_used=response.usage.total_tokens if response.usage else None,
            metadata={"finish_reason": response.choices[0].finish_reason},
        )

    async def _complete_anthropic(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int],
        **kwargs: Any,
    ) -> LLMResponse:
        """Complete using Anthropic API."""
        # Extract system message if present
        system_message = None
        user_messages = []

        for msg in messages:
            if msg.role == "system":
                system_message = msg.content
            else:
                user_messages.append({"role": msg.role, "content": msg.content})

        response = await self._client.messages.create(
            model=self.model,
            max_tokens=max_tokens or 1024,
            temperature=self.temperature,
            system=system_message,
            messages=user_messages,
            **kwargs,
        )

        return LLMResponse(
            content=response.content[0].text,
            provider=self.provider.value,
            model=self.model,
            tokens_used=response.usage.input_tokens + response.usage.output_tokens,
            metadata={"stop_reason": response.stop_reason},
        )

    async def _complete_google(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int],
        **kwargs: Any,
    ) -> LLMResponse:
        """Complete using Google API."""
        # TODO: Implement Google Gemini integration
        raise NotImplementedError("Google Gemini integration not yet implemented")

    async def stream_complete(
        self,
        messages: List[LLMMessage],
        max_tokens: Optional[int] = None,
        **kwargs: Any,
    ):
        """Stream completions from the LLM.

        Args:
            messages: List of conversation messages
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific parameters

        Yields:
            Chunks of the response as they arrive
        """
        # TODO: Implement streaming support
        raise NotImplementedError("Streaming not yet implemented")
