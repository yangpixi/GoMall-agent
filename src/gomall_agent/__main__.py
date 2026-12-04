import asyncio

import grpc.aio
from dotenv import load_dotenv

from gomall_agent.agent.tools.registry import register_func
from gomall_agent.config import config
from gomall_agent.gen import agent_pb2_grpc
from gomall_agent.transport.grpc.server import AgentServer


async def main():
    load_dotenv()
    register_func("gomall_agent.agent.tools")

    server = grpc.aio.server()
    agent_pb2_grpc.add_agentServiceServicer_to_server(
        AgentServer(), server)
    server.add_insecure_port(f"127.0.0.1:{config.server.grpc_port}")

    await server.start()
    print(f"gRPC server listening on 127.0.0.1:{config.server.grpc_port}")
    try:
        await server.wait_for_termination()
    finally:
        await server.stop(grace=0)


def run():
    asyncio.run(main())


if __name__ == "__main__":
    run()
