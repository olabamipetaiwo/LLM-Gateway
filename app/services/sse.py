import json

from app.services.streaming import StreamEvent

# Takes one `StreamEvent` and returns a formatted string.
def encode_sse(
    event: StreamEvent,
) -> str:
    # Convert the event into a dictionary
    payload = event.model_dump(exclude_none=True)

    # Format the dictionary as an SSE message
    return f"event: {event.type}\n" f"data: {json.dumps(payload)}\n\n"
