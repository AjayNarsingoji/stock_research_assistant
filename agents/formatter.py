from langchain_core.messages import AIMessage
from prompts import get_prompt
from logs import tracer
from config import DISCLAIMER
from ._llm import call_llm, fmt

_NAME = "formatter"


def formatter_agent(state: dict) -> dict:
    tracer.start_agent(_NAME)
    state_with_disclaimer = {**state, "disclaimer": DISCLAIMER}
    system     = fmt(get_prompt(_NAME, "system"), state_with_disclaimer)
    user       = fmt(get_prompt(_NAME, "user"),   state_with_disclaimer)
    final_plan = call_llm(_NAME, system, user)

    # Belt-and-suspenders: guarantee the disclaimer is present even if the
    # model drops it from its output.
    if DISCLAIMER not in final_plan:
        final_plan = f"{final_plan}\n\n---\n{DISCLAIMER}"

    return {
        "final_report": final_plan,
        "messages":     [AIMessage(content=final_plan)],
    }
