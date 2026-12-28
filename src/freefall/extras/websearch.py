"""Free web search for the local extras (no API key, no paid service).

DuckDuckGo's HTML results page is asked first; the Wikipedia search API is the
fallback. Only HTTPS requests to those two fixed hosts are made, plus any
HTTPS link that DuckDuckGo returns. Tests pass a fake opener so nothing touches
the network. ``recommend_query`` turns a topic into a "best ... recommendations"
query, and ``spoken_answer`` builds the short line the app says.
"""

from __future__ import annotations

import html
import http.client
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any, Callable

DUCKDUCKGO_URL = "https://html.duckduckgo.com/html/"
WIKIPEDIA_URL = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "Freefall-Extras/1.0 (local assistant; free web search)"
MAX_QUERY = 200
MAX_BYTES = 400_000
TIMEOUT = 8.0
MAX_SPOKEN = 900

Opener = Callable[..., Any]
SearchFn = Callable[..., list["Result"]]


class WebSearchError(ValueError):
    """The web search could not be done or returned nothing usable."""


@dataclass(frozen=True)
class Result:
    title: str
    url: str
    snippet: str
    source: str = "web"

    def as_dict(self) -> dict[str, str]:
        return {"title": self.title, "url": self.url, "snippet": self.snippet, "source": self.source}


def clean_query(value: str) -> str:
    """Collapse spaces and cap the length of a search query."""
    query = " ".join(str(value or "").split())[:MAX_QUERY].strip()
    if not query:
        raise WebSearchError("Say what to search the web for.")
    return query


def recommend_query(topic: str) -> str:
    """The search query used for a spoken recommendation request."""
    clean = clean_query(topic)
    stripped = re.sub(r"^(?:me\s+)?(?:a|an|the|some)\s+", "", clean, flags=re.I).strip()
    return f"best {stripped or clean} recommendations"[:MAX_QUERY]


def _host(url: str) -> str:
    host = (urllib.parse.urlsplit(url).hostname or "").casefold()
    return host[4:] if host.startswith("www.") else host


def _fetch(url: str, opener: Opener | None = None, *, data: bytes | None = None) -> bytes:
    if not url.startswith("https://"):
        raise WebSearchError("refusing a search URL that is not HTTPS.")
    request = urllib.request.Request(
        url, data=data, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/json"}
    )
    open_fn = opener or urllib.request.urlopen
    try:
        with open_fn(request, timeout=TIMEOUT) as response:
            final = str(getattr(response, "geturl", lambda: url)() or url)
            if not final.startswith("https://"):
                raise WebSearchError("the search service redirected to an insecure address.")
            raw = response.read(MAX_BYTES + 1)
    except WebSearchError:
        raise
    except (OSError, urllib.error.URLError, ValueError, http.client.HTTPException) as exc:
        raise WebSearchError(f"the search service could not be reached ({exc}).") from exc
    if len(raw) > MAX_BYTES:
        raise WebSearchError("the search service sent a reply that is too large.")
    return bytes(raw)


def _clean_ddg_url(href: str) -> str | None:
    href = html.unescape(href).strip()
    if not href or any(ch.isspace() or ord(ch) < 0x20 for ch in href):
        return None
    if href.startswith("//"):
        href = "https:" + href
    elif not urllib.parse.urlsplit(href).scheme:
        href = urllib.parse.urljoin("https://duckduckgo.com/", href)
    parts = urllib.parse.urlsplit(href)
    host = (parts.hostname or "").casefold()
    if host == "duckduckgo.com" or host.endswith(".duckduckgo.com"):
        if parts.path.rstrip("/") != "/l":
            return None
        query = urllib.parse.parse_qs(parts.query)
        href = (query.get("uddg") or [""])[0]
    if not href.startswith("https://"):
        return None
    final = urllib.parse.urlsplit(href)
    host = (final.hostname or "").casefold()
    if not host or host == "duckduckgo.com" or host.endswith(".duckduckgo.com"):
        return None
    return href


class _DuckParser(HTMLParser):
    """Collect (url, title, snippet) rows from a DuckDuckGo HTML results page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.results: list[tuple[str, str, str]] = []
        self._url: str | None = None
        self._title: list[str] = []
        self._snippet: list[str] = []
        self._in_title = False
        self._snippet_tag: str | None = None
        self._title_tag = ""
        self._ad_depth = 0

    def _finish(self) -> None:
        if self._url:
            title = " ".join("".join(self._title).split())
            snippet = " ".join("".join(self._snippet).split())
            if title:
                self.results.append((self._url, title, snippet[:300]))
        self._url = None
        self._title = []
        self._snippet = []
        self._in_title = False
        self._snippet_tag = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in ("a", "div", "span"):
            return
        attr = dict(attrs)
        classes = set((attr.get("class") or "").split())
        if self._ad_depth:
            if tag == "div":
                self._ad_depth += 1
            return
        if tag == "div" and ({"result--ad", "result--ads"} & classes):
            self._finish()
            self._ad_depth = 1
            return
        if tag == "a" and "result__a" in classes:
            self._finish()
            url = _clean_ddg_url(attr.get("href") or "")
            if url:
                self._url = url
                self._in_title = True
                self._title_tag = tag
        elif "result__snippet" in classes and self._url is not None and not self._in_title:
            self._snippet = []
            self._snippet_tag = tag

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title.append(data)
        elif self._snippet_tag is not None:
            self._snippet.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "div" and self._ad_depth:
            self._ad_depth -= 1
            return
        if self._ad_depth:
            return
        if self._in_title and tag == self._title_tag:
            self._in_title = False
        elif self._snippet_tag is not None and tag == self._snippet_tag:
            self._snippet_tag = None


def _duckduckgo(query: str, limit: int, opener: Opener | None) -> list[Result]:
    data = urllib.parse.urlencode({"q": query}).encode("utf-8")
    raw = _fetch(DUCKDUCKGO_URL, opener, data=data)
    parser = _DuckParser()
    parser.feed(raw.decode("utf-8", errors="replace"))
    parser.close()
    parser._finish()
    out: list[Result] = []
    seen: set[str] = set()
    for url, title, snippet in parser.results:
        if url in seen:
            continue
        seen.add(url)
        out.append(Result(title[:200], url, snippet, "web"))
        if len(out) >= limit:
            break
    return out


def _wikipedia(query: str, limit: int, opener: Opener | None) -> list[Result]:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": limit,
            "utf8": 1,
        }
    )
    raw = _fetch(f"{WIKIPEDIA_URL}?{params}", opener)
    try:
        data = json.loads(raw.decode("utf-8", errors="replace"))
    except ValueError as exc:
        raise WebSearchError("the search service sent an unreadable reply.") from exc
    hits = data.get("query", {}).get("search", []) if isinstance(data, dict) else []
    out: list[Result] = []
    for hit in hits if isinstance(hits, list) else []:
        if not isinstance(hit, dict):
            continue
        title = " ".join(str(hit.get("title") or "").split())
        if not title:
            continue
        url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"), safe="()_,-")
        text = re.sub(r"<[^>]+>", " ", str(hit.get("snippet") or ""))
        snippet = " ".join(html.unescape(text).split())
        out.append(Result(title[:200], url, snippet[:300], "wikipedia"))
        if len(out) >= limit:
            break
    return out


def search(query: str, *, limit: int = 5, opener: Opener | None = None) -> list[Result]:
    """Search the web for free: DuckDuckGo first, then Wikipedia."""
    clean = clean_query(query)
    try:
        count = max(1, min(10, int(limit)))
    except (TypeError, ValueError) as exc:
        raise WebSearchError("limit must be a whole number.") from exc
    ddg_error = ""
    try:
        results = _duckduckgo(clean, count, opener)
    except WebSearchError as exc:
        results, ddg_error = [], str(exc)
    if results:
        return results[:count]
    try:
        results = _wikipedia(clean, count, opener)
    except WebSearchError as exc:
        message = " ".join(part for part in (ddg_error, str(exc)) if part)
        raise WebSearchError(message) from exc
    if results:
        return results[:count]
    raise WebSearchError(ddg_error or f'no web results for "{clean}".')


def spoken_answer(
    query: str,
    *,
    kind: str = "search",
    limit: int = 3,
    search_fn: SearchFn = search,
) -> str:
    """A short spoken answer from free web search, or a plain reason it cannot."""
    topic = " ".join(str(query or "").split())[:MAX_QUERY].strip()
    if not topic:
        if kind == "recommend":
            return "Say what you want a recommendation for."
        return "Say what to search the web for."
    ask = recommend_query(topic) if kind == "recommend" else topic
    try:
        results = search_fn(ask, limit=limit)
    except WebSearchError as exc:
        return f"I could not search the web: {exc}"[:MAX_SPOKEN]
    if not results:
        return f'No web results for "{topic}".'
    parts: list[str] = []
    for item in results[:limit]:
        snippet = " ".join(item.snippet.split())
        if len(snippet) > 140:
            snippet = snippet[:137].rstrip() + "..."
        tail = f" - {snippet}" if snippet else ""
        parts.append(f"{item.title} ({_host(item.url)}){tail}")
    if kind == "recommend":
        lead = f"Recommendations for {topic}: "
    else:
        lead = f'Web results for "{topic}": '
    return (lead + "; ".join(parts))[:MAX_SPOKEN]
