from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import streamlit as st

DEFAULT_MODE = "Fast"


@dataclass(frozen=True)
class ModeConfig:
    model_name: str
    display_label: str
    temperature: float
    max_tokens: int
    top_p: float


MODE_CONFIGS: dict[str, ModeConfig] = {
    "Fast": ModeConfig(
        model_name="gemma:2b",
        display_label="⚡ Fast",
        temperature=0.7,
        max_tokens=250,
        top_p=0.9,
    ),
    "Slow": ModeConfig(
        model_name="mistral",
        display_label="🐢 Slow",
        temperature=0.8,
        max_tokens=500,
        top_p=0.95,
    ),
}


def initialize_chat_state() -> None:
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("mode", DEFAULT_MODE)
    st.session_state.setdefault("is_generating", False)

    if st.session_state.mode not in MODE_CONFIGS:
        st.session_state.mode = DEFAULT_MODE


def get_mode_config(mode: str | None = None) -> ModeConfig:
    selected_mode = mode or st.session_state.get("mode", DEFAULT_MODE)
    return MODE_CONFIGS.get(selected_mode, MODE_CONFIGS[DEFAULT_MODE])


def format_mode_label(mode: str) -> str:
    return get_mode_config(mode).display_label


def append_message(
    role: str,
    content: str,
    meta: dict[str, Any] | None = None,
) -> None:
    st.session_state.messages.append(
        {
            "role": role,
            "content": content,
            "meta": meta or {},
        }
    )


def append_user_message(prompt: str) -> None:
    append_message("user", prompt)


def append_assistant_message(
    content: str,
    *,
    model_name: str,
    latency: float | None = None,
) -> None:
    meta: dict[str, Any] = {"model": model_name}
    if latency is not None:
        meta["latency"] = latency

    append_message("assistant", content, meta=meta)
