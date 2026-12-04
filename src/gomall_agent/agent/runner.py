import json
import traceback
from collections.abc import AsyncIterator
from typing import Any

from openai import AsyncOpenAI

from gomall_agent.agent.models.chat_tool import ChatTool
from gomall_agent.agent.models.stream_response import StreamEvent
from gomall_agent.config import AgentConfig


class LLMService:
    def __init__(self, secret_key: str, config: AgentConfig, tools: dict[str, ChatTool]):
        self._secret_key = secret_key
        self._stream = config.stream
        self._reasoning_effort = config.reasoning_effort
        self._model = config.model
        self._base_url = config.base_url
        self._client = AsyncOpenAI(
            api_key=self._secret_key,
            base_url=self._base_url
        )
        self._tools = tools
        self._messages: list[dict[str, Any]] = [
            {"role": "system", "content": "You are a helpful assistant"}
        ]  # message list

    def ask(self, message: str) -> AsyncIterator[StreamEvent]:
        self._messages.append({"role": "user", "content": message})
        return self._agent_loop(max_loop=20)

    async def _agent_loop(self, max_loop: int) -> AsyncIterator[StreamEvent]:

        try:
            for _ in range(max_loop):
                stream = await self._client.chat.completions.create(
                    model=self._model,
                    messages=self._messages,
                    stream=self._stream,
                    reasoning_effort=self._reasoning_effort,
                    tools=[x.func_des for x in self._tools.values()],
                )

                thinking_parts: list[str] = []
                content_parts: list[str] = []
                tools = {}
                has_printed_thinking = False
                has_printed_reply = False

                # handle llm stream
                async for chunk in stream:
                    finish_reason = chunk.choices[0].finish_reason
                    if finish_reason == "stop":
                        yield StreamEvent(
                            kind="done",
                        )
                    delta = chunk.choices[0].delta
                    if hasattr(delta, "reasoning_content") and delta.reasoning_content:
                        thinking_parts.append(delta.reasoning_content)
                        if not has_printed_thinking:
                            print("\nTHINKING: ", end="")
                            has_printed_thinking = True
                        print(delta.reasoning_content, end="", flush=True)
                        yield StreamEvent(
                            kind="thinking",
                            content=delta.reasoning_content
                        )

                    if delta.tool_calls:
                        for tool_call in delta.tool_calls:
                            index = tool_call.index
                            if index not in tools:
                                tools[index] = {
                                    "id": tool_call.id,
                                    "function": {
                                        "arguments": "",
                                        "name": tool_call.function.name
                                    },
                                    "type": "function"
                                }
                            if tool_call.function.arguments:
                                tools[index]["function"]["arguments"] += tool_call.function.arguments

                    if delta.content:
                        if not has_printed_reply:
                            print("\nREPLY: ", end="")
                            has_printed_reply = True
                        print(delta.content, end="", flush=True)
                        content_parts.append(delta.content)

                        # returns text chunk directly
                        yield StreamEvent(
                            kind="text",
                            content=delta.content
                        )

                full_content = "".join(content_parts)
                full_thinking = "".join(thinking_parts)
                if full_content:
                    self._messages.append({"role": "assistant", "content": full_content})
                if full_thinking:
                    self._messages.append({"role": "assistant", "reasoning_content": full_thinking})

                if len(tools) == 0:
                    return

                self._messages.append({"role": "assistant", "tool_calls": [tools[i] for i in sorted(tools)]})

                # calling function
                for func_detail in tools.values():
                    calling_id = func_detail["id"]
                    parameters = json.loads(func_detail["function"]["arguments"])
                    func_name = func_detail["function"]["name"]
                    func = self._tools.get(func_name).func
                    res = func(**parameters)

                    self._messages.append({"role": "tool", "tool_call_id": calling_id, "content": str(res)})
        except Exception:
            traceback.print_exc()
            raise
