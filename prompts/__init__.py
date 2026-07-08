from config import ACTIVE_PROMPT_VERSIONS
from . import supervisor, news, fundamentals, risk, formatter

_REGISTRY = {
    "supervisor":   supervisor.VERSIONS,
    "news":         news.VERSIONS,
    "fundamentals": fundamentals.VERSIONS,
    "risk":         risk.VERSIONS,
    "formatter":    formatter.VERSIONS,
}


def get_prompt(agent: str, role: str) -> str:
    version = ACTIVE_PROMPT_VERSIONS[agent]
    return _REGISTRY[agent][version][role]


def get_search_query(agent: str, key: str) -> str:
    version = ACTIVE_PROMPT_VERSIONS[agent]
    return _REGISTRY[agent][version][key]
