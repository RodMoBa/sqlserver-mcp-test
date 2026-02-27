"""
MCP (Model Context Protocol) integration utilities.
Handles tool conversion and MCP server initialization.
"""

import os
from typing import Any, Dict

from mcp.client.stdio import stdio_client, StdioServerParameters


def mcp_tool_to_openai_function(tool: Any) -> Dict[str, Any]:
    """
    Convert an MCP tool definition to an OpenAI function format.
    
    Args:
        tool: MCP tool object with name, description, and inputSchema.
        
    Returns:
        Dictionary formatted for OpenAI function calling.
    """
    schema = getattr(tool, "inputSchema", None) or getattr(tool, "input_schema", None) or {}
    if not schema:
        schema = {"type": "object", "properties": {}}

    return {
        "type": "function",
        "name": tool.name,
        "description": tool.description or "",
        "parameters": schema,
    }


def create_server_params(command: str, args: list, env: Dict[str, str] = None) -> StdioServerParameters:
    """
    Create MCP server parameters for stdio communication.
    
    Args:
        command: The command to execute (e.g., "python").
        args: Arguments to pass to the command.
        env: Environment variables (defaults to current environment).
        
    Returns:
        Configured StdioServerParameters instance.
    """
    if env is None:
        env = os.environ.copy()
        
    return StdioServerParameters(
        command=command,
        args=args,
        env=env,
    )


async def get_mcp_tools(session):
    """
    List available MCP tools and convert to OpenAI format.
    
    Args:
        session: Active ClientSession instance.
        
    Returns:
        List of tools in OpenAI function format.
    """
    tools_resp = await session.list_tools()
    return [mcp_tool_to_openai_function(t) for t in tools_resp.tools]
