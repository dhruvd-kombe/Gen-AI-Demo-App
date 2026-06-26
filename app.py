from __future__ import annotations

import streamlit as st
from typing import Tuple
import time

from core.generator.generator import generate_text
from core.generator.ollama_client import OllamaError
from core.prompts.prompt_builder import build_prompt
from configs.settings import WORKFLOWS


def _mode_defaults(mode: str) -> Tuple[str, float, int, float, str]:
    """Return (model_name, temperature, max_tokens, top_p, badge) for speed mode."""
    if mode == "Fast":
        return ("gemma:2b", 0.7, 250, 0.9, "⚡ Fast Mode — gemma:2b")
    return ("mistral", 0.8, 500, 0.95, "🐢 Slow Mode — mistral")


def _render_messages() -> None:
    for msg in st.session_state.messages:
        role = msg.get("role", "user")
        with st.chat_message(role):
            st.markdown(msg.get("content", ""))
            if role == "assistant" and msg.get("meta"):
                meta = msg["meta"]
                model = meta.get("model")
                latency = meta.get("latency")
                if model and latency is not None:
                    st.caption(f"Generated using {model} in {latency:.2f} seconds")


def main() -> None:
    st.set_page_config(page_title="Local LLM Text Generator", layout="centered")
    st.title("Local LLM Text Generator")

    if "mode" not in st.session_state:
        st.session_state.mode = "Fast"
    if "current_model" not in st.session_state:
        st.session_state.current_model = "gemma:2b"
    if "messages" not in st.session_state:
        st.session_state.messages = []

    workflow_label = st.sidebar.selectbox("Workflow", [w[0] for w in WORKFLOWS])
    workflow_map = {w[0]: w[1] for w in WORKFLOWS}
    workflow = workflow_map[workflow_label]

    control_col, chat_col = st.columns([2, 10])

    with control_col:
        seg = getattr(st, "segmented_control", None)
        if seg is not None:
            options = ["⚡ Fast", "🐢 Slow"]
            try:
                selection = st.segmented_control(
                    "",
                    options=options,
                    key="mode_selector",
                    value="⚡ Fast" if st.session_state.mode == "Fast" else "🐢 Slow",
                )
            except TypeError:
                selection = None
            if selection == options[0]:
                st.session_state.mode = "Fast"
            elif selection == options[1]:
                st.session_state.mode = "Slow"
        else:
            try:
                selection = st.radio(
                    "",
                    options=("⚡ Fast", "🐢 Slow"),
                    index=0 if st.session_state.mode == "Fast" else 1,
                    horizontal=True,
                    key="mode_selector",
                )
                if selection == "⚡ Fast":
                    st.session_state.mode = "Fast"
                elif selection == "🐢 Slow":
                    st.session_state.mode = "Slow"
            except TypeError:
                b1, b2 = st.columns([1, 1])
                with b1:
                    if st.button("⚡ Fast"):
                        st.session_state.mode = "Fast"
                with b2:
                    if st.button("🐢 Slow"):
                        st.session_state.mode = "Slow"

        mode = st.session_state.mode
        _, _, _, _, badge = _mode_defaults(mode)
        st.info(badge)

    model_name, temperature, max_tokens, top_p, _ = _mode_defaults(st.session_state.mode)
    st.session_state.current_model = model_name

    with chat_col:
        _render_messages()
        user_input = st.chat_input(placeholder="Ask anything")

    if user_input:
        prompt = user_input.strip()
        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})
            final_prompt = build_prompt(workflow, prompt)

            start = time.perf_counter()
            try:
                result = generate_text(
                    final_prompt,
                    model=model_name,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    top_p=top_p,
                )
            except OllamaError as e:
                st.error(f"Ollama Error: {str(e)}")
                st.session_state.messages.append({"role": "assistant", "content": "Error: Ollama unreachable.", "meta": {}})
            except Exception as e:
                st.error(f"Generation failed: {e}")
                st.session_state.messages.append({"role": "assistant", "content": f"Error: {e}", "meta": {}})
            else:
                end = time.perf_counter()
                latency = result.get("latency") if result.get("latency") is not None else (end - start)
                assistant_text = result.get("text", "")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_text,
                    "meta": {"model": model_name, "latency": latency},
                })

    if not user_input:
        pass


if __name__ == "__main__":
    main()
