"""
Real-time web search module for jw_claw.

Priority chain:
  1. Tavily API  (if TAVILY_API_KEY is set and not a placeholder)
  2. DuckDuckGo  (HTML scrape, no key required)
  3. Returns None → caller falls back to LLM knowledge search

Usage:
    from jw_claw.core_v2.web_search import search_web
    result = await search_web("query string", max_results=5)
    if result is None:
        # use LLM fallback
"""
from __future__ import annotations

import logging
import os
import re
from typing import Optional

logger = logging.getLogger("jw_claw.web_search")

_TAVILY_ENDPOINT = "https://api.tavily.com/search"
_DDG_ENDPOINT = "https://html.duckduckgo.com/html/"

# Placeholder values that mean "not configured"
_PLACEHOLDER_PREFIXES = ("your-", "placeholder", "xxx", "todo", "changeme", "sk-xxx")


def _is_real_key(key: Optional[str]) -> bool:
    if not key:
        return False
    key_lower = key.lower().strip()
    return not any(key_lower.startswith(p) for p in _PLACEHOLDER_PREFIXES)


def _get_tavily_key() -> Optional[str]:
    key = os.environ.get("TAVILY_API_KEY", "").strip()
    if _is_real_key(key):
        return key
    # also try loading from project .env if not yet in env
    try:
        from pathlib import Path
        env_path = Path(__file__).resolve().parents[2] / ".env"
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line.startswith("TAVILY_API_KEY="):
                    candidate = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if _is_real_key(candidate):
                        os.environ["TAVILY_API_KEY"] = candidate
                        return candidate
    except Exception:
        pass
    return None


async def _search_tavily(query: str, max_results: int = 5) -> Optional[str]:
    """Search via Tavily API. Returns formatted text or None."""
    api_key = _get_tavily_key()
    if not api_key:
        logger.debug("Tavily API key not configured")
        return None

    try:
        import aiohttp
        payload = {
            "api_key": api_key,
            "query": query,
            "search_depth": "basic",
            "max_results": max_results,
            "include_answer": True,
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(
                _TAVILY_ENDPOINT,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=15),
            ) as resp:
                if resp.status != 200:
                    logger.info("Tavily returned HTTP %d", resp.status)
                    return None
                data = await resp.json()

        parts: list[str] = []
        answer = data.get("answer", "")
        if answer:
            parts.append(f"[搜索摘要]\n{answer}")

        results = data.get("results", [])
        for i, r in enumerate(results[:max_results], 1):
            title = r.get("title", "")
            url = r.get("url", "")
            snippet = r.get("content", "")[:300]
            parts.append(f"{i}. {title}\n   来源: {url}\n   {snippet}")

        if not parts:
            return None

        return f"[实时搜索结果 via Tavily]\n\n" + "\n\n".join(parts)

    except ImportError:
        logger.info("aiohttp not installed, cannot use Tavily")
        return None
    except Exception as exc:
        logger.info("Tavily search failed: %s", exc)
        return None


async def _search_duckduckgo(query: str, max_results: int = 5) -> Optional[str]:
    """Search via DuckDuckGo HTML endpoint. No API key required."""
    try:
        import aiohttp
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
        params = {"q": query, "kl": "cn-zh"}
        async with aiohttp.ClientSession() as session:
            async with session.post(
                _DDG_ENDPOINT,
                data=params,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                if resp.status != 200:
                    return None
                html = await resp.text()

        # Simple regex extraction of results
        # DDG HTML result pattern: <a class="result__a" href="...">title</a>
        results = []
        title_pattern = re.compile(
            r'<a[^>]+class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
            re.DOTALL,
        )
        snippet_pattern = re.compile(
            r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>',
            re.DOTALL,
        )
        titles = title_pattern.findall(html)
        snippets = [m.group(1) for m in snippet_pattern.finditer(html)]

        for i, (url, title) in enumerate(titles[:max_results]):
            clean_title = re.sub(r"<[^>]+>", "", title).strip()
            snippet = ""
            if i < len(snippets):
                snippet = re.sub(r"<[^>]+>", "", snippets[i]).strip()[:200]
            results.append(f"{i+1}. {clean_title}\n   来源: {url}\n   {snippet}")

        if not results:
            return None

        return f"[实时搜索结果 via DuckDuckGo]\n\n" + "\n\n".join(results)

    except ImportError:
        logger.info("aiohttp not installed, cannot use DuckDuckGo search")
        return None
    except Exception as exc:
        logger.info("DuckDuckGo search failed: %s", exc)
        return None


async def search_web(query: str, max_results: int = 5) -> Optional[str]:
    """
    Search the web using available backends.
    Returns formatted search results string, or None if all backends fail.

    Priority: Tavily → DuckDuckGo → None
    """
    # 1. Try Tavily
    result = await _search_tavily(query, max_results=max_results)
    if result:
        logger.info("search_web: Tavily OK for query=%r", query[:60])
        return result

    # 2. Try DuckDuckGo
    result = await _search_duckduckgo(query, max_results=max_results)
    if result:
        logger.info("search_web: DuckDuckGo OK for query=%r", query[:60])
        return result

    logger.info("search_web: all backends failed for query=%r", query[:60])
    return None
