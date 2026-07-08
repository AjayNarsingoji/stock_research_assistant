from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import HumanMessage, AIMessage

from agents import (
    supervisor_agent,
    news_agent,
    fundamentals_agent,
    risk_agent,
    formatter_agent,
)
from logs import tracer, get_logger

_log = get_logger("graph")


class StockResearchState(TypedDict):
    messages:        Annotated[list, add_messages]
    user_query:      str
    horizon:          str
    risk_tolerance:   str
    focus_area:       str
    company:          str
    ticker:           str
    focus_areas:      str
    news_found:       str
    fundamentals:     str
    risk_assessment:  str
    final_report:     str


builder = StateGraph(StockResearchState)

builder.add_node("supervisor",   supervisor_agent)
builder.add_node("news",         news_agent)
builder.add_node("fundamentals", fundamentals_agent)
builder.add_node("risk",         risk_agent)
builder.add_node("formatter",    formatter_agent)

builder.add_edge(START,           "supervisor")
builder.add_edge("supervisor",    "news")
builder.add_edge("news",          "fundamentals")
builder.add_edge("fundamentals",  "risk")
builder.add_edge("risk",          "formatter")
builder.add_edge("formatter",     END)

checkpointer = InMemorySaver()

# ── Human-in-the-loop checkpoint ───────────────────────────────────────────────
# The graph pauses right after "supervisor" (before "news" runs) so a human can
# confirm — or correct — the company/ticker the LLM extracted. Everything
# downstream (News, Fundamentals, Risk, Formatter) costs real LLM + Tavily
# calls, so this is the highest-value place to put a person in the loop:
# catching a wrong ticker here avoids wasting the entire rest of the pipeline.
graph = builder.compile(checkpointer=checkpointer, interrupt_before=["news"])


def start_research(
    user_query:     str,
    thread_id:      str,
    horizon:        str = "Medium-term (months)",
    risk_tolerance: str = "Moderate",
    focus_area:     str = "General overview",
) -> dict:
    """
    Run the pipeline up to the human checkpoint (i.e. just the Supervisor).
    Returns the identified company/ticker/focus_areas for a human to review
    before the rest of the agents run.
    """
    tracer.reset(query=user_query, thread_id=thread_id)
    _log.info(
        "pipeline start | query=%r | horizon=%s | risk=%s | focus=%s",
        user_query, horizon, risk_tolerance, focus_area,
    )

    config = {"configurable": {"thread_id": thread_id}}
    graph.invoke(
    {
        "user_query":      user_query,
        "horizon":         horizon,
        "risk_tolerance":  risk_tolerance,
        "focus_area":      focus_area,
        "messages":        [HumanMessage(content=user_query)],
        "company":         "",
        "ticker":          "",
        "focus_areas":     "",
        "news_found":      "",
        "fundamentals":    "",
        "risk_assessment": "",
        "final_report":    "",
    },
    config,
    )
    # Read the checkpoint after Supervisor finishes
    snapshot = graph.get_state(config)
    # Debug log (optional)
    _log.info(
        "checkpoint reached | company=%s | ticker=%s",
        snapshot.values.get("company"),
        snapshot.values.get("ticker"),
        )


    _log.info("pipeline paused for human review | thread=%s", thread_id)
    snapshot = graph.get_state(config)
    return {
        "company":     snapshot.values.get("company", "Unknown"),
        "ticker":      snapshot.values.get("ticker", "Unknown"),
        "focus_areas": snapshot.values.get("focus_areas", focus_area),
    }


def get_thread_status(thread_id: str) -> dict:
    """
    Inspect where a thread currently stands, so the UI can decide what to
    render (fresh form vs. pending human review vs. finished report) even
    after a page refresh or switching between sidebar threads.
    """
    config = {"configurable": {"thread_id": thread_id}}
    try:
        snapshot = graph.get_state(config)
    except Exception:
        return {"status": "empty"}

    if not snapshot.values:
        return {"status": "empty"}

    if snapshot.next:  # graph is paused, waiting to run the remaining nodes
        return {
            "status":      "awaiting_review",
            "company":     snapshot.values.get("company", "Unknown"),
            "ticker":      snapshot.values.get("ticker", "Unknown"),
            "focus_areas": snapshot.values.get("focus_areas", ""),
        }

    if snapshot.values.get("final_report"):
        return {"status": "completed", "final_report": snapshot.values["final_report"]}

    return {"status": "empty"}


def submit_review(
    thread_id:   str,
    company:     str,
    ticker:      str,
    focus_areas: str,
) -> tuple[str, list, dict]:
    """
    Human approves (optionally after correcting) the Supervisor's findings.
    Patches the checkpointed state with the reviewed values, then resumes the
    graph through News -> Fundamentals -> Risk -> Formatter to completion.
    Returns (final_report, agent_traces, summary_dict), same shape as before.
    """
    config = {"configurable": {"thread_id": thread_id}}
    graph.update_state(config, {
        "company":     company,
        "ticker":      ticker,
        "focus_areas": focus_areas,
    })
    _log.info(
        "human review approved | thread=%s | company=%r | ticker=%r",
        thread_id, company, ticker,
    )

    result = graph.invoke(None, config)  # resume from the interrupt

    snapshot = graph.get_state(config)
    
    if snapshot.values:
        tracer._run_meta["query"] = snapshot.values.get(
        "user_query",
        tracer._run_meta["query"],
        )

    summary = tracer.summary()
    _log.info(
        "pipeline done | total_tokens=%d | cost=$%.6f | latency=%.0fms | searches=%d",
        summary["total_tokens"], summary["total_cost_usd"],
        summary["total_latency_ms"], summary["total_searches"],
    )
    tracer.save()
    return result["final_report"], list(tracer.traces), summary


def get_history(thread_id: str) -> list[dict]:
    config = {"configurable": {"thread_id": thread_id}}
    try:
        state = graph.get_state(config)
        history = []
        for m in state.values.get("messages", []):
            if isinstance(m, HumanMessage):
                history.append({"role": "user",      "content": m.content})
            elif isinstance(m, AIMessage):
                history.append({"role": "assistant", "content": m.content})
        return history
    except Exception:
        return []
