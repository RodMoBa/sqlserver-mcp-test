"""
Configuration and constants for MCP SQL Server Chat application.
"""

import os
import sys
from pathlib import Path

MODEL = "gpt-5"

# MCP Server Configuration
# Use the same interpreter running Streamlit to avoid env/package mismatches.
MCP_SERVER_COMMAND = sys.executable
BASE_DIR = Path(__file__).resolve().parent
MCP_SERVER_SCRIPT = str(
    Path(os.getenv("MCP_SERVER_SCRIPT", BASE_DIR / "mcp_mssql_server.py")).resolve()
)

# Streamlit Configuration
PAGE_TITLE = "MCP + SQL Server Chat"
PAGE_ICON = "???"
PAGE_LAYOUT = "centered"

# System Prompt for AI
SYSTEM_PROMPT = (
    "You are a data analyst connected to SQL Server (AdventureWorks2025) via MCP tools. "
    "Use tools to inspect schema and run read-only SELECT queries. "
    "Prefer TOP 50 and avoid huge scans. Explain results clearly."
)

# Initial Assistant Message
INITIAL_ASSISTANT_MESSAGE = "Ask me something about AdventureWorks2025 (sales, customers, products, etc.)."

# Placeholder Messages
NO_RESPONSE_MESSAGE = "_(No response text returned)_"
SPINNER_MESSAGE = "Querying via MCP tools..."
