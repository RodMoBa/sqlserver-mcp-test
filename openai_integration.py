"""
OpenAI integration utilities.
Handles OpenAI client initialization and response processing.
"""

import json
import os
from typing import Any, Dict, List

from openai import OpenAI


def initialize_openai_client() -> OpenAI:
    """
    Initialize OpenAI client with API key from environment.
    
    Returns:
        Configured OpenAI client instance.
        
    Raises:
        KeyError: If OPENAI_API_KEY environment variable is not set.
    """
    api_key = os.environ.get("mcp_sql_api_key") or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise KeyError("Set mcp_sql_api_key (or OPENAI_API_KEY) environment variable")
    return OpenAI(api_key=api_key)


def extract_function_calls(resp) -> List[Dict[str, Any]]:
    """
    Extract function/tool calls from OpenAI response.
    
    Args:
        resp: OpenAI response object containing output items.
        
    Returns:
        List of function calls with call_id, name, and arguments.
    """
    calls = []
    for item in resp.output:
        if item.type == "function_call":
            args = item.arguments
            if isinstance(args, str):
                args = json.loads(args) if args.strip() else {}
            calls.append({
                "call_id": item.call_id,
                "name": item.name,
                "arguments": args
            })
    return calls


def format_tool_output(call_id: str, result: Any) -> Dict[str, Any]:
    """
    Format tool execution result for OpenAI response.
    
    Args:
        call_id: The ID of the function call being responded to.
        result: The result/output from the tool execution.
        
    Returns:
        Formatted tool output dictionary.
    """
    return {
        "type": "function_call_output",
        "call_id": call_id,
        "output": json.dumps(result.model_dump(), default=str),
    }
