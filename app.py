import streamlit as st
import uuid

from config import (
    APP_TITLE, APP_ICON, APP_LAYOUT, SIDEBAR_TITLE, NEW_TRIP_LABEL,
    HOW_IT_WORKS, EXAMPLE_QUERIES, THREAD_ID_LEN,
    HORIZONS, RISK_TOLERANCES, FOCUS_AREAS, DISCLAIMER,
)
from graph import start_research, submit_review, get_thread_status, get_history
from logs import load_past_runs

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout=APP_LAYOUT)


def render_metrics(traces, summary):
    with st.expander("📊 Run Metrics — Tokens · Latency · Cost · Searches", expanded=False):
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Total Tokens",  f"{summary['total_tokens']:,}")
        m2.metric("Prompt Tokens", f"{summary['prompt_tokens']:,}")
        m3.metric("Output Tokens", f"{summary['completion_tokens']:,}")
        m4.metric("Est. Cost",     f"${summary['total_cost_usd']:.5f}")
        m5.metric("Total Latency", f"{summary['total_latency_ms'] / 1000:.1f}s")

        st.divider()
        st.markdown("**Per-Agent Breakdown**")
        rows = [
            {
                "Agent":           t.agent,
                "Latency (ms)":    f"{t.latency_ms:.0f}",
                "Prompt Tokens":   t.prompt_tokens,
                "Output Tokens":   t.completion_tokens,
                "Total Tokens":    t.total_tokens,
                "Tavily Searches": t.search_calls,
                "Est. Cost ($)":   f"{t.cost_usd:.6f}",
            }
            for t in traces
        ]
        st.table(rows)
        st.caption(
            "⚠️ Estimates based on Gemini 2.5 Flash pricing "
            "(input $0.30/M · output $2.50/M). Actual Google billing may differ."
        )


st.warning(DISCLAIMER)

with st.sidebar:
    st.header(SIDEBAR_TITLE)

    if "trips" not in st.session_state:
        st.session_state.trips = {}
    if "active_trip" not in st.session_state:
        st.session_state.active_trip = None

    if st.button(
    NEW_TRIP_LABEL,
    width="stretch",
    type="primary",
    ):
        new_id = str(uuid.uuid4())[:THREAD_ID_LEN]
        st.session_state.trips[new_id] = f"Research {len(st.session_state.trips) + 1}"
        st.session_state.active_trip   = new_id
        st.session_state.pop("query_prefill", None)
        st.rerun()

    st.divider()
    for tid, label in st.session_state.trips.items():
        prefix = "▶  " if tid == st.session_state.active_trip else "   "
        if st.button(f"{prefix}{label}", key=f"trip_{tid}", width="stretch"):
            st.session_state.active_trip = tid
            st.rerun()

    if st.session_state.trips:
        st.divider()
        st.caption(f"Thread: `{st.session_state.active_trip}`")

    st.divider()
    st.markdown("### How it works")
    st.markdown(HOW_IT_WORKS)


st.title(f"{APP_ICON} {APP_TITLE}")
tab_plan, tab_history = st.tabs(["📈  Research", "📋  Run History"])


with tab_plan:
    st.caption("Tell us a company or ticker — our AI agents handle the research.")

    if st.session_state.active_trip is None:
        st.info("👈 Click **➕ New Research Run** in the sidebar to begin.")
        st.stop()

    thread_id = st.session_state.active_trip
    status    = get_thread_status(thread_id)

    # ── State 1: pipeline already finished — show the report ──────────────────
    if status["status"] == "completed":
        history = get_history(thread_id)
        for msg in history:
            if msg["role"] == "user":
                with st.chat_message("user"):
                    st.markdown(msg["content"])
            elif msg["role"] == "assistant" and msg is history[-1]:
                with st.chat_message("assistant"):
                    st.markdown(msg["content"])
        saved = st.session_state.get(f"metrics_{thread_id}")
        if saved:
            render_metrics(saved["traces"], saved["summary"])
        st.stop()

    # ── State 2: paused at the human checkpoint — awaiting review ─────────────
    if status["status"] == "awaiting_review":
        st.subheader("🧑‍⚖️ Human Checkpoint — Confirm Before We Continue")
        st.caption(
            "Our Supervisor agent identified the company below. Everything "
            "after this point (News, Fundamentals, Risk, Formatter) costs "
            "real API calls, so please confirm — or correct — it first."
        )

        with st.container(border=True):
            r1, r2 = st.columns(2)
            with r1:
                reviewed_company = st.text_input("Company", value=status["company"], key=f"rev_company_{thread_id}")
            with r2:
                reviewed_ticker = st.text_input("Ticker", value=status["ticker"], key=f"rev_ticker_{thread_id}")
            reviewed_focus = st.text_area(
                "Focus areas", value=status["focus_areas"], key=f"rev_focus_{thread_id}", height=80,
            )

            c1, c2 = st.columns(2)
            with c1:
                approve_clicked = st.button(
                    "✅ Approve & Continue Research", type="primary", width="stretch",
                )
            with c2:
                restart_clicked = st.button(
                    "🔁 Wrong company — start over", width="stretch",
                )

        if restart_clicked:
            new_id = str(uuid.uuid4())[:THREAD_ID_LEN]
            st.session_state.trips[new_id] = f"Research {len(st.session_state.trips) + 1}"
            st.session_state.active_trip   = new_id
            st.session_state.pop("query_prefill", None)
            st.rerun()

        if approve_clicked:
            with st.chat_message("assistant"):
                with st.status("Continuing research with your confirmed details…", expanded=True) as run_status:
                    st.write("🔍 **News Agent** — pulling recent news, earnings & analyst views…")
                    st.write("💰 **Fundamentals Agent** — summarising financial health…")
                    st.write("⚠️ **Risk Agent** — surfacing debt, competition & regulatory risks…")
                    st.write("✍️  **Formatter** — compiling the research briefing…")
                    
                    try:
                        result, traces, summary = submit_review(
                            thread_id=thread_id,
                            company=reviewed_company,
                            ticker=reviewed_ticker,
                            focus_areas=reviewed_focus,
                            )
                        
                        run_status.update(
                            label="Your research briefing is ready! 📊",
                            state="complete",
                            )

                    except Exception as e:
                        run_status.update(
                            label="Research failed ❌",
                            state="error",
                            )
                        
                        st.error(
                            "Gemini server is busy or an unexpected error occurred."
                            )
            
                        st.exception(e)
                        st.stop()

                    st.markdown(result)

            st.session_state[f"metrics_{thread_id}"] = {"traces": traces, "summary": summary}
            render_metrics(traces, summary)
            st.session_state.trips[thread_id] = f"{reviewed_company} ({reviewed_ticker})"[:35]
            st.rerun()

        st.stop()

    # ── State 3: fresh thread — collect inputs and kick off the Supervisor ────
    st.subheader("🎯 Customise Your Research")
    col1, col2 = st.columns(2)
    with col1:
        horizon = st.selectbox("Investment horizon", HORIZONS, index=1, help="How long do you plan to hold?")
    with col2:
        risk_tolerance = st.selectbox("Risk tolerance", RISK_TOLERANCES, index=1, help="Your comfort with volatility")
    focus_area = st.selectbox("Focus", FOCUS_AREAS, help="What matters most to you here?")

    st.divider()

    st.subheader("📍 Which company or ticker?")
    st.caption("Click an example or type your own.")

    prefill = st.session_state.get("query_prefill", "")

    ex_cols = st.columns(len(EXAMPLE_QUERIES))
    for col, ex in zip(ex_cols, EXAMPLE_QUERIES):
        if col.button(ex, width="stretch"):
            st.session_state["query_prefill"] = ex
            st.rerun()

    user_query = st.text_input(
        label="query",
        value=prefill,
        placeholder="e.g. Research Apple (AAPL) for a long-term hold…",
        label_visibility="collapsed",
    )

    st.divider()

    if st.button("📈  Run Research", type="primary", width="stretch"):
        if not user_query.strip():
            st.warning("Please enter a company or ticker first.")
            st.stop()

        with st.chat_message("user"):
            st.markdown(
                f"**{user_query}**  \n"
                f"_{horizon} · {risk_tolerance} · {focus_area}_"
            )

        with st.chat_message("assistant"):
            with st.status(
                "🧠 Supervisor is identifying the company & ticker…",
                expanded=True,
            ) as run_status:
                
                st.write("🧠 **Supervisor** — identifying the company & ticker…")
                
                try:
                    start_research(
                        user_query=user_query,
                        thread_id=thread_id,
                        horizon=horizon,
                        risk_tolerance=risk_tolerance,
                        focus_area=focus_area,
                        )
                    
                    
                    run_status.update(
                        label="Paused for your review — please confirm the company below ⬇️",
                        state="complete",
                        )

                except Exception as e:
                    run_status.update(
                        label="Research failed ❌",
                        state="error",
                        )
                    st.error(
                        "Gemini server is busy or an unexpected error occurred."
                        )
                    st.exception(e)

                    st.stop()
                    
                st.session_state.trips[thread_id] = (
                    user_query[:35] + ("…" if len(user_query) > 35 else "")
                    )

                st.session_state["query_prefill"] = ""

                st.rerun()


with tab_history:
    st.subheader("📋 Past Runs")

    col_refresh, col_info = st.columns([1, 5])
    with col_refresh:
        if st.button("🔄 Refresh"):
            st.rerun()

    past_runs = load_past_runs(limit=100)

    if not past_runs:
        st.info("No runs logged yet. Run a research query to see logs here.")
    else:
        overview = [
            {
                "Run ID":        r.get("run_id", "—"),
                "Timestamp":     r.get("timestamp", "")[:19].replace("T", " "),
                "Query":         r.get("query", "")[:55],
                "Total Tokens":  r.get("summary", {}).get("total_tokens", 0),
                "Searches":      r.get("summary", {}).get("total_searches", 0),
                "Latency (s)":   f"{r.get('summary', {}).get('total_latency_ms', 0) / 1000:.1f}",
                "Est. Cost ($)": f"{r.get('summary', {}).get('total_cost_usd', 0):.5f}",
            }
            for r in past_runs
        ]
        st.dataframe(overview, width="stretch")
        st.divider()

        st.markdown("**Drill into a run**")
        run_ids = [r.get("run_id", "") for r in past_runs]
        chosen_id = st.selectbox("Select run", run_ids, label_visibility="collapsed")
        chosen = next((r for r in past_runs if r.get("run_id") == chosen_id), None)

        if chosen:
            s = chosen.get("summary", {})
            st.markdown(
                f"**Query:** {chosen.get('query')}  \n"
                f"**Thread:** `{chosen.get('thread_id')}` | "
                f"**Timestamp:** {chosen.get('timestamp', '')[:19].replace('T', ' ')}"
            )

            d1, d2, d3, d4, d5 = st.columns(5)
            d1.metric("Total Tokens",  f"{s.get('total_tokens', 0):,}")
            d2.metric("Prompt Tokens", f"{s.get('prompt_tokens', 0):,}")
            d3.metric("Output Tokens", f"{s.get('completion_tokens', 0):,}")
            d4.metric("Est. Cost",     f"${s.get('total_cost_usd', 0):.5f}")
            d5.metric("Latency",       f"{s.get('total_latency_ms', 0) / 1000:.1f}s")

            agent_rows = [
                {
                    "Agent":           a["agent"],
                    "Latency (ms)":    f"{a['latency_ms']:.0f}",
                    "Prompt Tokens":   a["prompt_tokens"],
                    "Output Tokens":   a["completion_tokens"],
                    "Total Tokens":    a["total_tokens"],
                    "Tavily Searches": a["search_calls"],
                    "Cost ($)":        f"{a['cost_usd']:.6f}",
                }
                for a in chosen.get("agents", [])
            ]
            st.table(agent_rows)

        st.divider()
        st.caption("Logs stored at: `run_logs/traces.jsonl` · `run_logs/app.log`")
