import httpx

from app.config import TAVILY_API_KEY


def web_search(query: str) -> list[dict] | str:
    try:
        response = httpx.post(
            "https://api.tavily.com/search",
            headers={"Authorization": f"Bearer {TAVILY_API_KEY}"},
            json={"query": query[:300], "max_results": 3, "search_depth": "basic"},
            timeout=15.0,
        )
        response.raise_for_status()
        results = response.json()["results"]
    except (httpx.HTTPError, KeyError, ValueError):
        return "Web search failed. Say you couldn't get live data."

    return [
        {"title": r.get("title", ""), "url": r.get("url", ""), "text": r.get("content", "")[:500]}
        for r in results
    ]