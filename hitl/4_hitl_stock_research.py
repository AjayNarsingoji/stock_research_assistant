"""
HUMAN IN THE LOOP — Pattern 4: STOCK RESEARCH APPROVAL

The agent receives a stock research request.

First, the Supervisor Agent identifies the
company and ticker.

Before performing expensive research, the graph
PAUSES and asks the human to verify that the
company and ticker are correct.

The human can

1. approve

or

2. provide the correct company and ticker.

After approval, the remaining research agents
continue automatically.

Flow:

Supervisor
      |
      |
interrupt()
      |
Human Review
      |
Command(resume=...)
      |
News
      |
Fundamentals
      |
Risk
      |
Formatter
      |
END

Install:

pip install langgraph

Run:

python 4_hitl_stock_research.py
"""

from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command


class State(TypedDict):

    query: str

    company: str

    ticker: str

    news: str

    fundamentals: str

    risks: str

    report: str


# ------------------------------------------------------------------
# nodes
# ------------------------------------------------------------------

def supervisor(state: State) -> dict:
    """
    Identify the company and ticker.

    (Dummy implementation for learning.)
    """

    query = state["query"].lower()

    if "tesla" in query:

        company = "Tesla"

        ticker = "TSLA"

    elif "apple" in query:

        company = "Apple"

        ticker = "AAPL"

    elif "microsoft" in query:

        company = "Microsoft"

        ticker = "MSFT"

    elif "nvidia" in query:

        company = "NVIDIA"

        ticker = "NVDA"

    else:

        company = "Unknown"

        ticker = "UNKNOWN"

    print(f"\nSupervisor identified")

    print(f"Company : {company}")

    print(f"Ticker  : {ticker}")

    return {

        "company": company,

        "ticker": ticker,

    }


def human_review(state: State) -> dict:
    """
    PAUSE.

    Ask the human to verify
    the identified company.
    """

    answer = interrupt(

        f"\nSupervisor identified\n\n"
        f"Company : {state['company']}\n"
        f"Ticker  : {state['ticker']}\n\n"
        f"Type 'approve' if correct.\n"
        f"Otherwise enter:\n"
        f"Company,Ticker\n\n"
        f"Example:\n"
        f"Tesla,TSLA\n"

    )

    if answer.strip().lower() == "approve":

        return {

            "company": state["company"],

            "ticker": state["ticker"]

        }

    parts = answer.split(",")

    if len(parts) == 2:

        return {

            "company": parts[0].strip(),

            "ticker": parts[1].strip(),

        }

    return {

        "company": state["company"],

        "ticker": state["ticker"]

    }





def news(state: State) -> dict:
    """
    News Agent

    Simulates collecting recent news
    about the company.
    """

    print(f"\nSearching latest news for {state['company']}...")

    news = (
        f"Latest News\n"
        f"-----------\n"
        f"{state['company']} announced strong quarterly earnings.\n"
        f"Analysts remain optimistic.\n"
        f"Market sentiment is currently positive."
    )

    return {

        "news": news

    }


def fundamentals(state: State) -> dict:
    """
    Fundamentals Agent

    Simulates financial analysis.
    """

    print(f"\nAnalysing fundamentals for {state['company']}...")

    fundamentals = (
        "Fundamental Analysis\n"
        "--------------------\n"
        "Revenue Growth : Strong\n"
        "Profit Margin  : Healthy\n"
        "Debt           : Low\n"
        "Cash Flow      : Positive\n"
        "Overall Rating : Good"
    )

    return {

        "fundamentals": fundamentals

    }


def risk(state: State) -> dict:
    """
    Risk Agent

    Simulates risk analysis.
    """

    print(f"\nAssessing risks for {state['company']}...")

    risks = (
        "Risk Assessment\n"
        "---------------\n"
        "• Market volatility\n"
        "• Regulatory uncertainty\n"
        "• Competition\n"
        "Overall Risk : Medium"
    )

    return {

        "risks": risks

    }


def formatter(state: State) -> dict:
    """
    Formatter Agent

    Combines everything into one report.
    """

    print("\nGenerating final report...")

    report = (
        "\n"
        "=========================================\n"
        "        STOCK RESEARCH REPORT\n"
        "=========================================\n\n"
        f"Company : {state['company']}\n"
        f"Ticker  : {state['ticker']}\n\n"
        f"{state['news']}\n\n"
        f"{state['fundamentals']}\n\n"
        f"{state['risks']}\n\n"
        "Recommendation\n"
        "--------------\n"
        "This is a demonstration report.\n"
        "Do your own research before investing.\n"
        "=========================================\n"
    )

    print(report)

    return {

        "report": report

    }



# ------------------------------------------------------------------
# graph
# ------------------------------------------------------------------

builder = StateGraph(State)

builder.add_node("supervisor", supervisor)
builder.add_node("human_review", human_review)
builder.add_node("news", news)
builder.add_node("fundamentals", fundamentals)
builder.add_node("risk", risk)
builder.add_node("formatter", formatter)

builder.add_edge(START, "supervisor")
builder.add_edge("supervisor", "human_review")
builder.add_edge("human_review", "news")
builder.add_edge("news", "fundamentals")
builder.add_edge("fundamentals", "risk")
builder.add_edge("risk", "formatter")
builder.add_edge("formatter", END)

graph = builder.compile(
    checkpointer=InMemorySaver()
)


# ------------------------------------------------------------------
# run
# ------------------------------------------------------------------

if __name__ == "__main__":

    config = {
        "configurable": {
            "thread_id": "hitl-stock-1"
        }
    }

    print("=" * 60)
    print("HITL Pattern 4: Stock Research Approval")
    print("=" * 60)

    query = input("\nEnter stock research request: ")

    # STEP 1
    # Run until interrupt()

    result = graph.invoke(
        {
            "query": query,
            "company": "",
            "ticker": "",
            "news": "",
            "fundamentals": "",
            "risks": "",
            "report": "",
        },
        config,
    )

    # STEP 2
    # Show interrupt message

    interrupt_msg = result["__interrupt__"][0].value

    print(interrupt_msg, end="")

    # STEP 3
    # Human responds

    human_input = input()

    # STEP 4
    # Resume graph

    final = graph.invoke(
        Command(
            resume=human_input
        ),
        config,
    )

    print("\n")
    print("=" * 60)
    print("FINAL REPORT")
    print("=" * 60)

    print(final["report"])

    print("\nDone.")