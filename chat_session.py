"""
Chat session management.
Handles message history and session state persistence.
"""

from typing import Dict, List

import streamlit as st

from config import SYSTEM_PROMPT, INITIAL_ASSISTANT_MESSAGE


def initialize_session_state() -> None:
    """
    Initialize Streamlit session state with default chat messages.
    Called once per session.
    """
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "assistant",
                "content": INITIAL_ASSISTANT_MESSAGE,
            },
        ]


def get_messages() -> List[Dict[str, str]]:
    """
    Get current message history from session state.
    
    Returns:
        List of messages with role and content.
    """
    return st.session_state.messages


def add_user_message(content: str) -> None:
    """
    Add a user message to the session.
    
    Args:
        content: The user's message text.
    """
    st.session_state.messages.append({
        "role": "user",
        "content": content,
    })


def add_assistant_message(content: str) -> None:
    """
    Add an assistant message to the session.
    
    Args:
        content: The assistant's response text.
    """
    st.session_state.messages.append({
        "role": "assistant",
        "content": content,
    })


def get_display_messages() -> List[Dict[str, str]]:
    """
    Get messages suitable for display (excluding system messages).
    
    Returns:
        List of non-system messages.
    """
    return [m for m in st.session_state.messages if m["role"] != "system"]
