from langchain_core.messages import AIMessage
from prompts import get_search_query
from tools import search_market_news
from logs import tracer
from ._llm import fmt

_NAME = "news"


def news_agent(state: dict) -> dict:
    tracer.start_agent(_NAME)

    def q(key: str) -> str:
        return fmt(get_search_query(_NAME, key), state)

    recent_news    = search_market_news.invoke(q("search_recent_news"));    tracer.count_search(_NAME)
    earnings       = search_market_news.invoke(q("search_earnings"));       tracer.count_search(_NAME)
    analyst_rating = search_market_news.invoke(q("search_analyst_rating")); tracer.count_search(_NAME)
    sector_trends  = search_market_news.invoke(q("search_sector_trends"));  tracer.count_search(_NAME)

    news_found = (
        f"### 📰 Recent News\n{recent_news}\n\n"
        f"### 💵 Earnings\n{earnings}\n\n"
        f"### 🎯 Analyst Ratings\n{analyst_rating}\n\n"
        f"### 🏭 Sector Trends\n{sector_trends}"
    )

    tracer.end_agent_no_llm(_NAME, search_calls=4)
    return {
        "news_found": news_found,
        "messages":   [AIMessage(content="Searched recent news, earnings, analyst ratings, and sector trends.")],
    }
