from langchain_core.messages import AIMessage
from prompts import get_prompt
from logs import tracer
from ._llm import call_llm, fmt

_NAME = "fundamentals"


def fundamentals_agent(state: dict) -> dict:
    tracer.start_agent(_NAME)
    system       = fmt(get_prompt(_NAME, "system"), state)
    user         = fmt(get_prompt(_NAME, "user"),   state)
    fundamentals = call_llm(_NAME, system, user)
    return {
        "fundamentals": fundamentals,
        "messages":     [AIMessage(content="Fundamentals summary prepared.")],
    }
