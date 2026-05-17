import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Absolute path to mcp_server/server.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SERVER_PATH = os.path.join(BASE_DIR, "..", "..", "..", "mcp_server", "server.py")
SERVER_PATH = os.path.normpath(SERVER_PATH)

async def call_mcp_tool(tool_name: str, arguments: dict) -> str:
    server_params = StdioServerParameters(
        command="python",
        args=[SERVER_PATH],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments=arguments)
            if result.content:
                return result.content[0].text
            return "No guideline found."

def get_guideline_from_mcp(symptom: str) -> str:
    return asyncio.run(call_mcp_tool("get_medical_guideline", {"symptom": symptom}))