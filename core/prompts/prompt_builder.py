"""Prompt templates and builder used by the Streamlit UI workflows.

Provides simple prompt construction for supported workflows.
"""
from __future__ import annotations

from typing import Literal

Workflow = Literal["free", "blog", "email", "summarize"]


def build_prompt(workflow: Workflow, user_input: str) -> str:
    """Build a prompt string for the given workflow.

    Args:
        workflow: One of 'free', 'blog', 'email', 'summarize'
        user_input: Raw user input text

    Returns:
        A prompt string to send to the model.
    """
    if workflow == "free":
        return f"User: {user_input}\nAssistant:"
    if workflow == "blog":
        return (
            "You are a helpful assistant. Write a well-structured blog post with an intro, headings, and conclusion.\n"
            f"Topic: {user_input}\nBlog post:"
        )
    if workflow == "email":
        return (
            "You are a helpful assistant. Write a professional email using an appropriate tone.\n"
            f"Input: {user_input}\nEmail:"
        )
    if workflow == "summarize":
        return (
            "You are a helpful assistant. Summarize the following text concisely, preserving key points.\n"
            f"Text:\n{user_input}\nSummary:"
        )

    return f"User: {user_input}\nAssistant:"
