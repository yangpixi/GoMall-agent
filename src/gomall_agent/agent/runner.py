import json
import os

from dotenv import load_dotenv
from openai import OpenAI, Stream
from openai.types.chat import ChatCompletionChunk

from gomall_agent.agent.models.steam_response import StreamResponse
from gomall_agent.agent.utils.tool import tool
from gomall_agent.config import config

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_KEY"),
    base_url=config.agent.base_url
)

messages = [
    {"role": "system", "content": "You are a helpful assistant"}
]


@tool
def add_num(num1: int, num2: int) -> int:
    """
    计算两数之和
    :param num1: 第一个数字
    :param num2: 第二个数字
    :return: 两数之和
    """
    return num1 + num2


@tool
def multiple_num(num1: int, num2: int) -> int:
    """
    计算两数之积
    :param num1: 第一个数字
    :param num2: 第二个数字
    :return: 两数之积
    """
    return num1 * num2


registered_tools = {
    "add_num": add_num,
    "multiple_num": multiple_num
}


def send_message(messages: list):
    return client.chat.completions.create(
        model=config.agent.model,
        messages=messages,
        stream=config.agent.stream,
        reasoning_effort=config.agent.reasoning_effort,
        tools=[add_num.func_des, multiple_num.func_des],
    )


def handle_stream(stream: Stream[ChatCompletionChunk]) -> StreamResponse:
    thinking = ""
    content = ""
    tools = {}
    has_printed_thinking = False
    has_printed_reply = False
    for chunk in stream:
        delta = chunk.choices[0].delta
        if hasattr(delta, "reasoning_content") and delta.reasoning_content:
            thinking += delta.reasoning_content
            if not has_printed_thinking:
                print("\nTHINKING: ", end="")
                has_printed_thinking = True
            print(delta.reasoning_content, end="", flush=True)
        if delta.content:
            content += delta.content
            if not has_printed_reply:
                print("\nREPLY: ", end="")
                has_printed_reply = True
            print(delta.content, end="", flush=True)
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
    return StreamResponse(
        content=content,
        thinking=thinking,
        tool_calls=tools
    )


# noinspection PyTypeChecker
def chat(message: str):
    messages.append({"role": "user", "content": message})

    stream = send_message(messages)
    response = handle_stream(stream)

    if len(response.tool_calls) != 0:
        messages.append({"role": "assistant", "tool_calls": response.tool_calls.values()})
        for func_detail in response.tool_calls.values():
            calling_id = func_detail["id"]
            parameters = json.loads(func_detail["function"]["arguments"])
            func_name = func_detail["function"]["name"]
            func = registered_tools.get(func_name).func
            res = func(**parameters)

            messages.append({"role": "tool", "tool_call_id": calling_id, "content": str(res)})

        # after calling all tools
        stream = send_message(messages)
        handle_stream(stream)
    else:
        messages.append({"role": "assistant", "content": response.content})


if __name__ == "__main__":
    while True:
        msg = input("\n请输入问题: ")
        if msg == "exit":
            break
        chat(msg)
