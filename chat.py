"""
Chat turn orchestration.
Coordinates MCP tool discovery, OpenAI calls, and tool execution.
"""

import os
from typing import Any, Dict, List

from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client

from config import MODEL, MCP_SERVER_COMMAND, MCP_SERVER_SCRIPT
from mcp_integration import create_server_params, get_mcp_tools
from openai_integration import (
    initialize_openai_client,
    extract_function_calls,
    format_tool_output,
)


async def run_chat_turn(messages: List[Dict[str, str]], model: str = MODEL) -> str:
    """
    Execute one full chat turn with MCP tool integration.
    
    Process:
    1. Initialize MCP server connection
    2. Discover available tools from MCP
    3. Call OpenAI with tools
    4. If tool calls are made, execute them via MCP
    5. Feed results back to OpenAI in a loop until no more tool calls
    6. Return final text response
    
    Args:
        messages: Chat message history.
        model: The OpenAI model to use.
        
    Returns:
        Final text response from OpenAI.
    """
    client = initialize_openai_client()
    
    server_params = create_server_params(
        command=MCP_SERVER_COMMAND,
        args=[MCP_SERVER_SCRIPT],
        env=os.environ.copy(),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Get available tools from MCP
            openai_tools = await get_mcp_tools(session)

            # Initial OpenAI call
            resp = client.responses.create(
                model=model,
                input=messages,
                tools=openai_tools,
            )

            # Loop: process tool calls until none remain
            while True:
                calls = extract_function_calls(resp)
                
                if not calls:
                    # No more tool calls, return final response
                    return resp.output_text or ""

                # Execute all tool calls
                tool_outputs = []
                for call in calls:
                    result = await session.call_tool(
                        call["name"],
                        call["arguments"]
                    )
                    tool_outputs.append(
                        format_tool_output(call["call_id"], result)
                    )

                # Send tool results back to OpenAI
                resp = client.responses.create(
                    model=model,
                    previous_response_id=resp.id,
                    input=tool_outputs,
                    tools=openai_tools,
                )
