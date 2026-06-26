"""Application settings used by the Streamlit UI."""
from __future__ import annotations

from typing import List, Tuple

# Workflows presented in the UI (label, key)
WORKFLOWS: List[Tuple[str, str]] = [
    ("Free Prompt", "free"),
    ("Blog Generator", "blog"),
    ("Email Generator", "email"),
    ("Summarizer", "summarize"),
]
