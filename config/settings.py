# ── Gemini API ─────────────────────────────────────────────────────────────────
GEMINI_MODEL = "gemini-2.5-flash"

# ── Tavily ────────────────────────────────────────────────────────────────────
TAVILY_MAX_RESULTS  = 5
TAVILY_SEARCH_DEPTH = "advanced"   # "basic" | "advanced"

# ── Active prompt versions — change here to switch globally ───────────────────
ACTIVE_PROMPT_VERSIONS = {
    "supervisor":   "v1",
    "news":         "v1",
    "fundamentals": "v1",
    "risk":         "v1",
    "formatter":    "v1",
}

# ── App UI ────────────────────────────────────────────────────────────────────
APP_TITLE      = "AI Stock Research Assistant"
APP_ICON       = "📈"
APP_LAYOUT     = "wide"
SIDEBAR_TITLE  = "📊 My Research"
NEW_TRIP_LABEL = "➕ New Research Run"
THREAD_ID_LEN  = 8

# ── User preference options ───────────────────────────────────────────────────
HORIZONS       = ["Short-term (weeks)", "Medium-term (months)", "Long-term (years)"]
RISK_TOLERANCES = ["Conservative", "Moderate", "Aggressive"]
FOCUS_AREAS    = ["General overview", "Growth potential", "Value / valuation", "Dividend income"]

# ── Sidebar static text ───────────────────────────────────────────────────────
HOW_IT_WORKS = (
    "1. **Supervisor** — parses the company/ticker & your focus\n"
    "2. **News Agent** — pulls recent news & analyst views via Tavily\n"
    "3. **Fundamentals Agent** — summarises financial health\n"
    "4. **Risk Agent** — surfaces risks: debt, competition, regulation, macro\n"
    "5. **Formatter** — polishes into a research briefing"
)

# ── Example query chips ───────────────────────────────────────────────────────
EXAMPLE_QUERIES = [
    "Research Apple (AAPL) for a long-term hold",
    "Is NVIDIA overvalued right now?",
    "Research Tesla for a medium-term position",
    "Give me a quick overview of Microsoft",
]

# ── Disclaimer shown in the UI and appended to every output ───────────────────
DISCLAIMER = (
    "⚠️ **This is not financial advice.** This tool summarises publicly "
    "available information for research purposes only. It is not a "
    "substitute for advice from a licensed financial advisor. Verify all "
    "figures independently before making any investment decision."
)
