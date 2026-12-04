from typing import Any, Literal

from pydantic import BaseModel


class StreamResponse(BaseModel):
    thinking: str
    content: str
    tool_calls: dict[int, Any]

class StreamEvent(BaseModel):
    kind: Literal["thinking", "text", "done"]
    content: str = ""
    tool_calls: dict[int, Any] = {}
