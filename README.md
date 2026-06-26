# Local LLM Text Generator (llm-demo)

A production-quality demo application showcasing local LLM text generation workflows using Ollama and Streamlit.

## Project Overview

This demo demonstrates:

- Prompt workflows (free, blog, email, summarizer)
- Using a local Ollama model for inference (`mistral`)
- Configurable generation parameters (temperature, max tokens, top_p)
- Prompt building and response formatting
- Interactive Streamlit UI with configuration sidebar
- Error handling and input validation

## Architecture

- `app.py` — Streamlit UI and orchestration
- `core/generator/ollama_client.py` — HTTP client for Ollama
- `core/generator/generator.py` — Orchestrates inference and measures latency
- `core/prompts/prompt_builder.py` — Prompt templates and builder
- `core/formatter/formatter.py` — Output cleaning and formatting
- `core/validators/validator.py` — Input validation
- `configs/settings.py` — App constants and lists
- `tests/` — Unit tests for core modules

## Setup

Requirements:

- Python 3.10+
- Ollama installed and models available locally

Install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Ensure Ollama is running locally and the `mistral` model is available:

```powershell
ollama serve
ollama pull mistral
```

Start the Streamlit app:

```bash
streamlit run app.py
```

## Usage

1. Open the app in your browser (Streamlit will provide the URL).
2. Configure model parameters in the sidebar.
3. Choose a workflow and enter a prompt.
4. Click `Generate` and view formatted output.

## Sample Prompts

- Write a blog on AI: "Write a 700-word blog post about the impact of AI on education."
- Summarize text: Paste a long article and choose `Summarizer`.
- Professional email: "Write a follow-up email to a client about project timeline delays."

## Notes

- The app talks to the Ollama `/api/generate` endpoint on `http://localhost:11434`.
- All code is designed to run locally — no cloud APIs required.

## Tests

Run tests with pytest:

```bash
pip install pytest
pytest -q
```
