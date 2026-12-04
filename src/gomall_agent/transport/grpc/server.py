import os

import grpc.aio

from gomall_agent.agent.runner import LLMService
from gomall_agent.agent.tools.registry import registered_tools
from gomall_agent.config import config
from gomall_agent.gen import agent_pb2_grpc, agent_pb2


class AgentServer(agent_pb2_grpc.agentServiceServicer):
    async def Ask(
            self,
            request: agent_pb2.AskRequest,
            context: grpc.aio.ServicerContext
    ):
        msg = request.message.strip()
        if not msg:
            await context.abort(grpc.StatusCode.INVALID_ARGUMENT, "message must not be null")

        llm = LLMService(os.getenv("SECRET_KEY") or "", config.agent, registered_tools)

        async for chunk in llm.ask(msg):
            if chunk.kind == "text":
                yield agent_pb2.AskResponse(text_delta=agent_pb2.TextDelta(text=chunk.content))
            if chunk.kind == "done":
                yield agent_pb2.AskResponse(completed=agent_pb2.Completed())