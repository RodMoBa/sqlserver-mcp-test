"""
Main Streamlit application.
UI layer for MCP SQL Server Chat.
"""

import asyncio

import streamlit as st

from config import (
    MODEL,
    PAGE_TITLE,
    PAGE_ICON,
    PAGE_LAYOUT,
    NO_RESPONSE_MESSAGE,
    SPINNER_MESSAGE,
)
from chat import run_chat_turn
from chat_session import (
    initialize_session_state,
    get_messages,
    get_display_messages,
    add_user_message,
    add_assistant_message,
)


def configure_page() -> None:
    """Configure Streamlit page settings and title."""
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout=PAGE_LAYOUT,
    )
    st.title(f"{PAGE_ICON} {PAGE_TITLE} (AdventureWorks2025)")


def render_sidebar() -> str:
    """
    Render sidebar with settings.
    
    Returns:
        The selected model name.
    """
    with st.sidebar:
        st.header("Settings")
        model = st.text_input("Model", value=MODEL)
        st.caption("Set OPENAI_API_KEY in your environment.")
        st.caption("MCP server: mcp_mssql_server.py (stdio)")
        st.caption("DB: AdventureWorks2025 (from your .env)")
    return model


def render_message_history() -> None:
    """Display chat history (excluding system messages)."""
    for message in get_display_messages():
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def handle_user_input(prompt: str, model: str) -> None:
    """
    Handle user input, get AI response, and display results.
    
    Args:
        prompt: The user's input prompt.
        model: The OpenAI model to use.
    """
    # Add user message to session and display
    add_user_message(prompt)
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get and display assistant response
    with st.chat_message("assistant"):
        with st.spinner(SPINNER_MESSAGE):
            try:
                answer = _run_async_chat(
                    model.strip() or MODEL,
                    get_messages(),
                )
            except Exception as e:
                answer = f"Error: {str(e)}"
                st.error(answer)
            else:
                st.markdown(answer if answer else NO_RESPONSE_MESSAGE)

    # Add assistant message to session
    add_assistant_message(answer)


def _run_async_chat(model: str, messages: list) -> str:
    """
    Run async chat function with proper event loop handling.
    
    Args:
        model: The OpenAI model to use.
        messages: Chat message history.
        
    Returns:
        Text response from OpenAI.
    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        # No event loop is running, create a new one
        return asyncio.run(run_chat_turn(messages, model))
    else:
        # Event loop already running (rare on most setups)
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(asyncio.run, run_chat_turn(messages, model))
            return future.result()


def main() -> None:
    """Main application entry point."""
    configure_page()
    initialize_session_state()
    
    # Render sidebar and get current model
    current_model = render_sidebar()
    
    # Render chat history
    render_message_history()
    
    # Handle new user input
    prompt = st.chat_input("Ask a question (e.g., 'Top 10 products by revenue last year')")
    if prompt:
        handle_user_input(prompt, current_model)


if __name__ == "__main__":
    main()
