"""MCP stdio server exposing read-only SQL Server tools."""

import os
import re
from typing import Any

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

from mcp.server.fastmcp import FastMCP

if load_dotenv is not None:
    load_dotenv()

mcp = FastMCP("mssql-server")


def _get_connection_string() -> str:
    connection_string = os.getenv("MSSQL_CONNECTION_STRING")
    if connection_string:
        return connection_string

    server = os.getenv("MSSQL_SERVER")
    if not server:
        raise ValueError(
            "Set MSSQL_CONNECTION_STRING or MSSQL_SERVER (and related MSSQL_* vars)."
        )

    database = os.getenv("MSSQL_DATABASE", "AdventureWorks2025")
    driver = os.getenv("MSSQL_DRIVER", "ODBC Driver 18 for SQL Server")
    username = os.getenv("MSSQL_USER")
    password = os.getenv("MSSQL_PASSWORD")
    trusted = os.getenv("MSSQL_TRUSTED_CONNECTION", "yes")
    encrypt = os.getenv("MSSQL_ENCRYPT", "yes")
    trust_server_certificate = os.getenv("MSSQL_TRUST_SERVER_CERTIFICATE", "yes")

    parts = [
        f"DRIVER={{{driver}}}",
        f"SERVER={server}",
        f"DATABASE={database}",
        f"Encrypt={encrypt}",
        f"TrustServerCertificate={trust_server_certificate}",
    ]

    if username and password:
        parts.append(f"UID={username}")
        parts.append(f"PWD={password}")
    else:
        parts.append(f"Trusted_Connection={trusted}")

    return ";".join(parts)


def _connect():
    try:
        import pyodbc
    except ImportError as exc:
        raise ImportError(
            "pyodbc is required for mcp_mssql_server.py. Install it with: pip install pyodbc"
        ) from exc

    timeout = int(os.getenv("MSSQL_CONNECT_TIMEOUT", "30"))
    return pyodbc.connect(_get_connection_string(), timeout=timeout)


def _rows_to_dicts(cursor, rows: list[Any]) -> list[dict[str, Any]]:
    columns = [col[0] for col in (cursor.description or [])]
    return [dict(zip(columns, row)) for row in rows]


def _ensure_read_only_select(query: str) -> str:
    normalized = query.strip().rstrip(";")
    if not normalized:
        raise ValueError("Query cannot be empty.")

    if not re.match(r"(?is)^select\b", normalized):
        raise ValueError("Only SELECT statements are allowed.")

    blocked = re.search(
        r"(?is)\b(insert|update|delete|merge|drop|alter|create|truncate|exec(?:ute)?|grant|revoke|deny)\b",
        normalized,
    )
    if blocked:
        raise ValueError(f"Blocked keyword in query: {blocked.group(1)}")

    return normalized


def _apply_top_limit(query: str, limit: int) -> str:
    if re.match(r"(?is)^select\s+top\s+\d+", query):
        return query
    return re.sub(r"(?is)^select\b", f"SELECT TOP {limit}", query, count=1)


@mcp.tool()
def list_tables(schema: str = "dbo") -> list[dict[str, Any]]:
    """List base tables for a schema."""
    sql = """
    SELECT TABLE_SCHEMA, TABLE_NAME
    FROM INFORMATION_SCHEMA.TABLES
    WHERE TABLE_TYPE = 'BASE TABLE' AND TABLE_SCHEMA = ?
    ORDER BY TABLE_NAME
    """
    with _connect() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, (schema,))
        rows = cursor.fetchall()
        return _rows_to_dicts(cursor, rows)


@mcp.tool()
def describe_table(table_name: str, schema: str = "dbo") -> list[dict[str, Any]]:
    """Describe columns for a table."""
    sql = """
    SELECT
        COLUMN_NAME,
        DATA_TYPE,
        IS_NULLABLE,
        CHARACTER_MAXIMUM_LENGTH,
        NUMERIC_PRECISION,
        NUMERIC_SCALE
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
    ORDER BY ORDINAL_POSITION
    """
    with _connect() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, (schema, table_name))
        rows = cursor.fetchall()
        return _rows_to_dicts(cursor, rows)


@mcp.tool()
def run_select_query(query: str, limit: int = 50) -> list[dict[str, Any]]:
    """Run a read-only SELECT query. Adds TOP <limit> when missing."""
    if limit < 1 or limit > 500:
        raise ValueError("limit must be between 1 and 500")

    safe_query = _ensure_read_only_select(query)
    bounded_query = _apply_top_limit(safe_query, limit)

    with _connect() as conn:
        cursor = conn.cursor()
        cursor.execute(bounded_query)
        rows = cursor.fetchall()
        return _rows_to_dicts(cursor, rows)


if __name__ == "__main__":
    mcp.run(transport="stdio")
