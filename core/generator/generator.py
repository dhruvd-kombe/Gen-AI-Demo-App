"""Generation orchestration.

Handles parameter injection, latency measurement, and response shaping.
"""
from __future__ import annotations

import time
import logging
from typing import Any, Dict, Tuple

from .ollama_client import generate as ollama_generate, OllamaError

logger = logging.getLogger(__name__)


def generate_text(prompt: str, model: str = "mistral", temperature: float = 0.8, max_tokens: int = 500, top_p: float = 0.95) -> Dict[str, Any]:
    """Generate text using Ollama with explicit parameters.

    Args:
        prompt: The prompt string to send.
        model: Model identifier to request from Ollama.
        temperature: Sampling temperature.
        max_tokens: Maximum tokens to generate.
        top_p: Top-p nucleus sampling parameter.

    Returns:
        dict with keys `text`, `latency`, and `raw`.
    """
    start = time.perf_counter()
    try:
        resp = ollama_generate(prompt, options={
            "model": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": top_p,
        })
    except OllamaError:
        logger.exception("OllamaError during generation")
        raise
    latency = time.perf_counter() - start
    return {"text": resp.get("text", ""), "latency": latency, "raw": resp.get("raw")}
