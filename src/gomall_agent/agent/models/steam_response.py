from typing import Any

from pydantic import BaseModel


class StreamResponse(BaseModel):
    thinking: str
    content: str
    tool_calls: dict[int, Any]