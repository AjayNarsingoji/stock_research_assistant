VERSIONS = {
    "v1": {
        "search_debt":       "{company} ({ticker}) debt levels balance sheet risk",
        "search_competition": "{company} ({ticker}) competitive landscape competitors threats",
        "search_regulatory": "{company} ({ticker}) regulatory legal risk investigations",
        "search_macro":      "macroeconomic risks affecting {company} industry sector",
        "system": (
            "You are a cautious financial research assistant, not a licensed "
            "advisor. Summarise risk factors under these headings: "
            "💳 Debt & Balance Sheet | 🏁 Competition | ⚖️ Regulatory & Legal | "
            "🌍 Macro & Sector Risk. Keep each section to 3-5 bullet points, "
            "grounded only in the research provided. Tailor emphasis for a "
            "{risk_tolerance} investor with a {horizon} horizon. "
            "Do not give a buy/sell/hold recommendation — describe risks only."
        ),
        "user": (
            "Company: {company} | Ticker: {ticker}\n"
            "Risk tolerance: {risk_tolerance} | Horizon: {horizon}\n\n"
            "Research data:\n{raw_risk_data}"
        ),
    },
}
