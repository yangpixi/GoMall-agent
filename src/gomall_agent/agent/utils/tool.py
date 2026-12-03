import inspect
from typing import Callable, Any

import pydantic
from openai import pydantic_function_tool

from gomall_agent.agent.models.chat_tool import ChatTool


def tool(func: Callable[..., Any]) -> ChatTool:
    sig = inspect.signature(func)
    args_dict = {
        name: param.annotation.__name__
        for name, param in sig.parameters.items()
    }

    model = pydantic.create_model(f"{func.__name__}_query", **args_dict)
    return ChatTool(
        func=func,
        func_des=pydantic_function_tool(model, name=func.__name__, description=func.__doc__)
    )
