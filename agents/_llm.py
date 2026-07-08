"""Shared Gemini LLM client + tracer wiring used by all agent modules."""

import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

from config import GEMINI_MODEL
from logs import tracer, get_logger

load_dotenv(override=True)

_api_key = os.getenv("GOOGLE_API_KEY")
if not _api_key:
    raise RuntimeError(
        "GOOGLE_API_KEY is not set. Add it to your .env file "
        "(get a key at https://aistudio.google.com/apikey)."
    )

_client = genai.Client(api_key=_api_key)
_log    = get_logger("agents.llm")


def call_llm(agent_name: str, system: str, user: str) -> str:
    _log.info("%s | prompt_chars=%d", agent_name, len(system) + len(user))

    response = _client.models.generate_content(
        model=GEMINI_MODEL,
        contents=user,
        config=types.GenerateContentConfig(system_instruction=system),
    )

    usage = response.usage_metadata
    prompt_tokens     = usage.prompt_token_count if usage else 0
    completion_tokens = usage.candidates_token_count if usage else 0

    tracer.end_agent(
        agent_name,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
    )
    return (response.text or "").strip()


def fmt(template: str, state: dict) -> str:
    """Format a prompt template with state fields, skipping missing keys."""
    try:
        return template.format(**state)
    except KeyError:
        for k, v in state.items():
            template = template.replace("{" + k + "}", str(v) if v else "")
        return template
