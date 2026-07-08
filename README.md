# AI Stock Research Assistant

A 5-agent LangGraph research assistant, built on the same pattern as the
Travel Planner project: Gemini for LLM calls, Tavily for real web search,
a per-agent tracer, and an `InMemorySaver` checkpointer for chat memory.

**This tool is for research summaries only — it is not financial advice**
and deliberately never outputs a buy/sell/hold recommendation (see Notes).

## Project structure

```
stock_research_assistant/
├── agents/
│   ├── __init__.py
│   ├── _llm.py         # Gemini client shared by all agents
│   ├── supervisor.py   # Parses query + preferences → company/ticker/focus_areas
│   ├── news.py         # 4 Tavily searches: recent news, earnings, ratings, sector
│   ├── fundamentals.py # LLM-only: factual financial-health summary, no recommendation
│   ├── risk.py         # 4 Tavily searches (debt/competition/regulatory/macro) + LLM
│   └── formatter.py    # Final briefing — always ends with the disclaimer
├── config/
│   ├── __init__.py
│   └── settings.py     # Gemini model, Tavily settings, prompt versions, disclaimer text
├── logs/
│   ├── __init__.py
│   └── tracer.py        # Per-agent latency/token/cost tracking → run_logs/
├── prompts/
│   ├── __init__.py
│   ├── supervisor.py
│   ├── news.py
│   ├── fundamentals.py
│   ├── risk.py
│   └── formatter.py
├── tools/
│   ├── __init__.py
│   └── search.py        # Tavily search wrapped as LangChain tools
├── graph.py              # Wires the 5 agents + InMemorySaver checkpointer
├── app.py                 # Streamlit UI
├── requirements.txt
└── .env.example
```

## Pipeline

```
START → supervisor → [ 🧑 human checkpoint ] → news → fundamentals → risk → formatter → END
```

### Human-in-the-loop (HITL) checkpoint

The graph is compiled with `interrupt_before=["news"]`, so it **pauses right
after the Supervisor** identifies the company/ticker and **before** any of
the paid News/Fundamentals/Risk agents run. In the UI you'll see a review
card where you can:

- ✅ **Approve & Continue** — optionally edit the Company / Ticker / Focus
  fields first (e.g. the Supervisor picked the wrong company for an ambiguous
  query); your edits are patched into graph state before it resumes.
- 🔁 **Start over** — if the Supervisor got it completely wrong, abandon this
  thread and start a fresh one.

This matters because a wrong ticker at step 1 would otherwise silently waste
every downstream LLM call and Tavily search. Catching it at the checkpoint
costs nothing and takes one click.

Under the hood, this is implemented with three functions in `graph.py`:

| Function               | What it does                                                             |
|------------------------|---------------------------------------------------------------------------|
| `start_research(...)`  | Runs only the Supervisor, then the graph pauses at the interrupt.         |
| `get_thread_status()`  | Tells the UI whether a thread is empty / awaiting review / completed.     |
| `submit_review(...)`   | Patches the (possibly-edited) company/ticker/focus into state and resumes the graph to completion. |

Because it's backed by the existing `InMemorySaver` checkpointer, the paused
state survives Streamlit reruns — you can switch to another sidebar thread
and come back, and the review card will still be there waiting.

## Setup

```bash
cd stock_research_assistant
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`:
```
GOOGLE_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

## Run

```bash
streamlit run app.py
```

## Notes — why this is built cautiously

- Every agent prompt that touches investment judgment (`fundamentals.py`,
  `risk.py`, `formatter.py`) explicitly instructs the model **not** to give a
  buy/sell/hold recommendation — only to summarise what the research shows.
- `formatter.py` appends the disclaimer in code (not just via prompt) as a
  backstop, so it's guaranteed to appear even if the model forgets it.
- If you extend this project (e.g. a "recommendation" agent), keep that
  framing: present the factual information needed for the user to decide,
  rather than telling them what to do. This isn't just a style choice —
  it's the right way to handle financial topics generally.
- Cost estimates use Gemini 2.5 Flash pricing — verify current rates at
  https://ai.google.dev/gemini-api/docs/pricing.
