import asyncio
from app.exceptions.exception import LLMTimeoutError
from collections.abc import AsyncIterator
from app.services.streaming import StreamEvent


# stops a stream if it waits too long for the next event
async def _with_idle_timeout(
    stream: AsyncIterator[StreamEvent],
    timeout_seconds: float,
) -> AsyncIterator[StreamEvent]:

    iterator = stream.__aiter__()

    while True:

        try:
            event = await asyncio.wait_for(
                anext(iterator),
                timeout=timeout_seconds,
            )

        except StopAsyncIteration:
            break

        except TimeoutError as exc:
            raise LLMTimeoutError("LLM stream became inactive.") from exc

        yield event


# Here’s how your function works:

#  Get the stream’s iterator

# ```
# iterator = stream.__aiter__()
# ```

# An iterator lets you fetch events one at a time. This is an asynchronous iterator, so fetching the next event may involve waiting.

# 2. Keep requesting events

# ```
# while True:
# ```

# Keep looping until the stream ends or an error occurs.

# 3. Wait for the next event, with a time limit

# ```
# event = await asyncio.wait_for(
#     anext(iterator),
#     timeout=timeout_seconds,
# )
# ```

# - `anext(iterator)` requests the next event.
# - `await` allows other asynchronous work to run while waiting.
# - `asyncio.wait_for(...)` limits how long that wait can take.

# Every iteration starts a fresh timeout for the next event.

# 4. Stop normally when there are no more events

# ```
# except StopAsyncIteration:
#     break
# ```

# `StopAsyncIteration` means the stream has finished. `break` exits the loop.

# 5. Raise an application error if the wait takes too long

# ```
# except TimeoutError as exc:
#     raise LLMTimeoutError("LLM stream became inactive.") from exc
# ```

# This converts the timeout into your application’s `LLMTimeoutError`. `from exc` preserves the original error for debugging.

# 6. Pass the event to the caller

# ```
# yield event
# ```

# `yield` hands over one event without ending the function. When the caller requests another event, execution resumes and the loop runs again.

# The flow is:

# Request next event → wait within timeout → yield event → repeat.
