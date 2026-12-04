from typing import Literal

from pydantic import BaseModel


class StreamEvent(BaseModel):
    """
    Represents a single event(the format) in a streaming response from an LLM provider.
    Each event can be a chunk of text, a signal that the stream is done, or other types of events.
    """
    type: Literal[
        "text_delta", # Represents a chunk of text from the model.
        "done", # Indicates that the model has finished sending text.
    ]

    text: str | None = None
