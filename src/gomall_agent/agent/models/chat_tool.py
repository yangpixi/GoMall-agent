from typing import Callable, Any

from openai.types.chat import ChatCompletionFunctionToolParam
from pydantic import BaseModel


class ChatTool(BaseModel):
    func: Callable[..., Any]
    func_des: ChatCompletionFunctionToolParam
