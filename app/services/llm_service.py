from app.providers.registry import ProviderRegistry
from app.config.retry import RetryPolicy
from app.config.schemas import Message
from app.providers.base import T
from app.services.streaming import StreamEvent
from abc import abstractmethod
from collections.abc import AsyncIterator
from app.helpers.idle_timeout import _with_idle_timeout


class LLMService:

    def __init__(
        self,
        registry: ProviderRegistry,
        default_provider: str,
        retry_policy: RetryPolicy,
        stream_idle_timeout_seconds: float,
    ):
        self.registry = registry
        self.default_provider = default_provider
        self.retry_policy = retry_policy
        self.stream_idle_timeout_seconds = stream_idle_timeout_seconds

    async def chat(
        self,
        messages: list[Message],
        provider_name: str | None = None,
        model: str | None = None,
    ) -> tuple[str, str, str]:

        selected_provider_name = provider_name or self.default_provider

        provider = self.registry.get(selected_provider_name)

        selected_model = model or provider.default_model

        async def operation():
            return await provider.generate(
                messages=messages,
                model=selected_model,
            )

        content = await self.retry_policy.execute(operation)

        return (
            content,
            provider.name,
            selected_model,
        )

    async def structured(
        self,
        messages: list[Message],
        output_schema: type[T],
        provider_name: str | None = None,
        model: str | None = None,
    ) -> tuple[T, str, str]:

        selected_provider_name = provider_name or self.default_provider

        provider = self.registry.get(selected_provider_name)

        selected_model = model or provider.default_model

        async def operation():
            return await provider.generate_structured(
                messages=messages,
                output_schema=output_schema,
                model=selected_model,
            )

        result = await self.retry_policy.execute(operation)

        return (
            result,
            provider.name,
            selected_model,
        )

    @abstractmethod
    async def stream(
    self,
    messages: list[Message],
    provider_name: str | None = None,
    model: str | None = None,
    ) -> AsyncIterator[StreamEvent]:

        selected_provider_name = (
            provider_name
            or self.default_provider
        )

        provider = self.registry.get(
            selected_provider_name
        )

        selected_model = (
            model
            or provider.default_model
        )

        provider_stream = provider.stream(
            messages=messages,
            model=selected_model,
        )

        async for event in _with_idle_timeout(
            provider_stream,
            self.stream_idle_timeout_seconds,
        ):
            yield event


# if `stream` has `@abstractmethod`, a child class must provide an implementation before you can create an instance of it, else ERROR: TypeError: Can't instantiate abstract class LLMService with abstract method stream
# The parent defines what method is required. Each child defines how it works

# Without `@abstractmethod`, the child is not required to implement that method. If it doesn’t, it inherits the parent’s version.

# For example, if the parent’s `stream()` only contains `pass`, calling it on the child runs that `pass`—it does nothing.

# - With `@abstractmethod`: Python prevents you from creating the child object if the required method is missing.
# - Without it: Python lets you create the object and use the parent’s method.
