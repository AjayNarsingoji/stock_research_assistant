from langchain_core.messages import AIMessage
from prompts import get_prompt, get_search_query
from tools import search_risk_factors
from logs import tracer
from ._llm import call_llm, fmt

_NAME = "risk"


def risk_agent(state: dict) -> dict:
    tracer.start_agent(_NAME)

    def q(key: str) -> str:
        return fmt(get_search_query(_NAME, key), state)

    raw_risk_data = "\n\n".join([
        f"Debt & Balance Sheet:\n{search_risk_factors.invoke(q('search_debt'))}",
        f"Competition:\n{search_risk_factors.invoke(q('search_competition'))}",
        f"Regulatory & Legal:\n{search_risk_factors.invoke(q('search_regulatory'))}",
        f"Macro & Sector:\n{search_risk_factors.invoke(q('search_macro'))}",
    ])
    tracer.count_search(_NAME)
    tracer.count_search(_NAME)
    tracer.count_search(_NAME)
    tracer.count_search(_NAME)

    system          = fmt(get_prompt(_NAME, "system"), state)
    user            = fmt(get_prompt(_NAME, "user"), {**state, "raw_risk_data": raw_risk_data})
    risk_assessment = call_llm(_NAME, system, user)

    return {
        "risk_assessment": risk_assessment,
        "messages":        [AIMessage(content="Risk assessment compiled.")],
    }
