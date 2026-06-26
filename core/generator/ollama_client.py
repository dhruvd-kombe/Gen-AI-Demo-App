"""
Ollama client for local inference via HTTP.
Compatible with Ollama /api/generate endpoint.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import requests
from requests.exceptions import RequestException, Timeout

logger = logging.getLogger(__name__)

OLLAMA_BASE = "http://localhost:11434"
GENERATE_PATH = "/api/generate"


class OllamaError(Exception):
    """Custom exception for Ollama errors."""
    pass


def generate(
    prompt: str,
    options: Optional[Dict[str, Any]] = None,
    timeout: int = 120
) -> Dict[str, Any]:
    """
    Send prompt to Ollama and return generated response.

    Args:
        prompt: User prompt
        options: Optional generation settings
        timeout: Request timeout

    Returns:
        Dictionary containing generated text
    """
    if not prompt.strip():
        raise OllamaError("Prompt cannot be empty.")

    if options is None:
        options = {}

    url = OLLAMA_BASE + GENERATE_PATH

    payload = {
        "model": options.get("model", "mistral"),
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": options.get("temperature", 0.7),
            "num_predict": options.get("max_tokens", 256),
            "top_p": options.get("top_p", 1.0),
        },
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=timeout
        )

        response.raise_for_status()

    except Timeout as e:
        logger.exception("Timeout")
        raise OllamaError("Generation timed out.") from e

    except RequestException as e:
        logger.exception("Connection error")
        raise OllamaError(f"Failed to connect to Ollama: {str(e)}") from e

    try:
        data = response.json()
    except Exception as e:
        raise OllamaError("Invalid JSON response from Ollama.") from e

    if "response" not in data:
        raise OllamaError(f"Unexpected Ollama response: {data}")

    generated_text = data["response"]

    return {
        "text": generated_text,
        "raw": data
    }