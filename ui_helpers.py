from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import streamlit as st

from state_helpers import MODE_CONFIGS, format_mode_label


def apply_app_styles() -> None:
    st.markdown(
        """
        <style>
            .stApp {
                background:
                    radial-gradient(circle at top, #eef4ff 0%, transparent 42%),
                    linear-gradient(180deg, #f8fafc 0%, #f3f6fb 100%);
            }

            [data-testid="stAppViewContainer"] [data-testid="stMainBlockContainer"] {
                max-width: 920px;
                padding-top: 2.5rem;
                padding-bottom: 9.5rem;
            }

            [data-testid="stSidebar"] {
                background: rgba(255, 255, 255, 0.72);
                backdrop-filter: blur(10px);
            }

            [data-testid="stBottomBlockContainer"] {
                background: linear-gradient(
                    180deg,
                    rgba(243, 246, 251, 0) 0%,
                    rgba(243, 246, 251, 0.9) 24%,
                    rgba(243, 246, 251, 0.98) 100%
                );
                border-top: 1px solid rgba(148, 163, 184, 0.22);
                padding: 1rem 0 1.2rem;
                backdrop-filter: blur(16px);
            }

            [data-testid="stBottomBlockContainer"] [data-testid="stColumn"] {
                align-self: end;
            }

            [data-testid="stBottomBlockContainer"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {
                min-height: 3.2rem;
                border-radius: 999px;
                border: 1px solid #d6dce6;
                background: #ffffff;
                box-shadow: 0 12px 30px rgba(15, 23, 42, 0.08);
            }

            [data-testid="stBottomBlockContainer"] [data-testid="stTextInput"] input {
                min-height: 3.2rem;
                border-radius: 999px;
                border: 1px solid #d6dce6;
                background: #ffffff;
                box-shadow: 0 12px 30px rgba(15, 23, 42, 0.08);
                padding-left: 1rem;
            }

            [data-testid="stBottomBlockContainer"] [data-testid="stTextInput"] input:focus {
                border-color: #94a3b8;
                box-shadow: 0 0 0 1px #94a3b8;
            }

            [data-testid="stBottomBlockContainer"] [data-testid="stFormSubmitButton"] button {
                min-height: 3.2rem;
                border-radius: 999px;
                border: none;
                background: #111827;
                color: #ffffff;
                font-weight: 600;
                box-shadow: 0 12px 30px rgba(15, 23, 42, 0.18);
            }

            [data-testid="stBottomBlockContainer"] [data-testid="stFormSubmitButton"] button:hover {
                background: #1f2937;
            }

            .app-header {
                margin-bottom: 1.75rem;
            }

            .app-eyebrow {
                margin: 0 0 0.45rem;
                color: #4f46e5;
                font-size: 0.85rem;
                font-weight: 700;
                letter-spacing: 0.08em;
                text-transform: uppercase;
            }

            .app-title {
                margin: 0;
                color: #0f172a;
                font-size: clamp(2rem, 4vw, 3.3rem);
                line-height: 1.05;
            }

            .app-subtitle {
                max-width: 680px;
                margin: 0.85rem 0 0;
                color: #475569;
                font-size: 1rem;
                line-height: 1.7;
            }

            .empty-state {
                padding: 3.5rem 0 2rem;
                text-align: center;
            }

            .empty-state h2 {
                margin: 0;
                color: #0f172a;
                font-size: 1.45rem;
            }

            .empty-state p {
                max-width: 520px;
                margin: 0.75rem auto 0;
                color: #64748b;
                line-height: 1.7;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_workflow_sidebar(workflows: Sequence[tuple[str, str]]) -> str:
    workflow_map = dict(workflows)

    with st.sidebar:
        st.markdown("## Workflow")
        workflow_label = st.selectbox(
            "Workflow",
            list(workflow_map),
            key="workflow_selector",
        )
        st.caption("Choose how the prompt should be framed before it is sent.")

    return workflow_map[workflow_label]


def render_header() -> None:
    st.markdown(
        """
        <div class="app-header">
            <p class="app-eyebrow">Local Ollama Chat</p>
            <h1 class="app-title">Chat with your local models</h1>
            <p class="app-subtitle">
                Keep the workflow in the sidebar, switch between Fast and Slow in the
                composer, and send prompts without losing the current rerun state.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_messages(messages: Sequence[Mapping[str, Any]]) -> None:
    if not messages:
        st.markdown(
            """
            <div class="empty-state">
                <h2>Start a conversation</h2>
                <p>
                    Fast uses <strong>gemma:2b</strong> for quick drafts. Slow uses
                    <strong>mistral</strong> for longer, more detailed replies.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    for message in messages:
        role = str(message.get("role", "assistant"))
        content = str(message.get("content", ""))
        meta = message.get("meta") or {}

        with st.chat_message(role):
            st.markdown(content)

            if role == "assistant" and isinstance(meta, Mapping):
                caption_parts: list[str] = []
                model_name = meta.get("model")
                latency = meta.get("latency")

                if model_name:
                    caption_parts.append(f"Model: {model_name}")
                if isinstance(latency, (int, float)):
                    caption_parts.append(f"{latency:.2f}s")

                if caption_parts:
                    st.caption(" · ".join(caption_parts))


def render_prompt_bar(*, disabled: bool = False) -> str | None:
    prompt = ""
    submitted = False

    with st.bottom:
        selector_col, composer_col = st.columns(
            [2.4, 7.6],
            gap="small",
            vertical_alignment="bottom",
        )

        with selector_col:
            st.selectbox(
                "Model speed",
                options=list(MODE_CONFIGS),
                key="mode",
                format_func=format_mode_label,
                label_visibility="collapsed",
                disabled=disabled,
                help="⚡ Fast uses gemma:2b. 🐢 Slow uses mistral.",
            )

        with composer_col:
            with st.form(
                "prompt_bar_form",
                clear_on_submit=True,
                enter_to_submit=True,
                border=False,
            ):
                input_col, submit_col = st.columns(
                    [8.4, 1.6],
                    gap="small",
                    vertical_alignment="bottom",
                )

                with input_col:
                    prompt = st.text_input(
                        "Ask anything",
                        placeholder="Ask anything...",
                        label_visibility="collapsed",
                        disabled=disabled,
                    )

                with submit_col:
                    submitted = st.form_submit_button(
                        "Send ↑",
                        use_container_width=True,
                        disabled=disabled,
                    )

    if not submitted:
        return None

    cleaned_prompt = prompt.strip()
    return cleaned_prompt or None
