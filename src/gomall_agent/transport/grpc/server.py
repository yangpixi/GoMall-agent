import grpc.aio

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
        # TODO invoke llm and return