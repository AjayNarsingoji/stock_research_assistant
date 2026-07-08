import json
from langchain_core.messages import AIMessage
from prompts import get_prompt
from logs import tracer
from ._llm import call_llm, fmt

_NAME = "supervisor"


def supervisor_agent(state: dict) -> dict:
    tracer.start_agent(_NAME)
    system = get_prompt(_NAME, "system")
    user   = fmt(get_prompt(_NAME, "user"), state)
    raw    = call_llm(_NAME, system, user)

    try:
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        parsed  = json.loads(cleaned)
        company     = parsed.get("company", "Unknown")
        ticker      = parsed.get("ticker", "Unknown")
        focus_areas = parsed.get("focus_areas", state.get("focus_area", "general overview"))
    except Exception:
        company     = "Unknown"
        ticker      = "Unknown"
        focus_areas = state.get("focus_area", "general overview")

    summary = (
        f"Researching **{company} ({ticker})**.\n"
        f"Horizon: {state.get('horizon')} · Risk tolerance: {state.get('risk_tolerance')} · "
        f"Focus: {state.get('focus_area')}"
    )

    return {
        "company":     company,
        "ticker":      ticker,
        "focus_areas": focus_areas,
        "messages":    [AIMessage(content=summary)],
    }
