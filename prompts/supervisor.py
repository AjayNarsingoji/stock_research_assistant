VERSIONS = {
    "v1": {
        "system": (
            "You are a research assistant that extracts structured information "
            "from an investment research request. "
            "Reply ONLY with valid JSON using exactly these keys: "
            '{"company": "...", "ticker": "...", "focus_areas": "..."}. '
            "If the ticker isn't given, infer the most likely one from the company "
            "name; if you truly can't tell, use 'Unknown'. "
            "Incorporate the user's investment horizon, risk tolerance, and stated "
            "focus into the 'focus_areas' field as a comma-separated list."
        ),
        "user": (
            "User query: {user_query}\n\n"
            "Preferences:\n"
            "- Investment horizon: {horizon}\n"
            "- Risk tolerance: {risk_tolerance}\n"
            "- Focus: {focus_area}\n\n"
            "Extract company, ticker, and a combined focus_areas string."
        ),
    },
}
