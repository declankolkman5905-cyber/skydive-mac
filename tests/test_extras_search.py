"""Offline tests for free web search, spoken recommendations and the CLI routes."""

from __future__ import annotations

import json
from urllib.parse import quote

import pytest

from freefall.extras import voice, websearch
from freefall.extras.__main__ import main

DDG_HTML = """
<html><body>
<div class="result results_links">
  <h2><a rel="nofollow" class="result__a" href="//duckduckgo.com/l/?uddg={good}&rut=abc">Best <b>Pizza</b> Guide</a></h2>
  <a class="result__snippet" href="//duckduckgo.com/l/?uddg={good}">Crisp crust and <b>tomato</b> tips.</a>
</div>
<div class="result result--ad">
  <a class="result__a" href="https://duckduckgo.com/y.js?ad=1">Buy ads here</a>
  <a class="result__snippet">Not a real result.</a>
</div>
<div class="result">
  <a class="result__a" href="https://example.org/pizza">Second Result</a>
  <div class="result__snippet">Another page about pizza.</div>
</div>
</body></html>
"""


class FakeResponse:
    def __init__(self, body: bytes, url: str = "https://example.test/") -> None:
        self._body = body
        self._url = url

    def read(self, size: int = -1) -> bytes:
        return self._body if size < 0 else self._body[:size]

    def geturl(self) -> str:
        return self._url

    def __enter__(self) -> FakeResponse:
        return self

    def __exit__(self, *exc: object) -> None:
        return None


def _wiki_json(titles: list[str]) -> bytes:
    hits = [{"title": t, "snippet": f'About <span class="searchmatch">{t}</span> &amp; more'} for t in titles]
    return json.dumps({"query": {"search": hits}}).encode("utf-8")


def test_duckduckgo_html_results_are_parsed_and_ads_are_skipped():
    good = quote("https://pizza.example/guide", safe="")
    seen: list[str] = []

    def opener(req, timeout=0):
        seen.append(req.full_url)
        return FakeResponse(DDG_HTML.format(good=good).encode("utf-8"))

    results = websearch.search("best pizza", limit=5, opener=opener)
    assert seen == ["https://html.duckduckgo.com/html/"]
    assert [(r.title, r.url, r.source) for r in results] == [
        ("Best Pizza Guide", "https://pizza.example/guide", "web"),
        ("Second Result", "https://example.org/pizza", "web"),
    ]
    assert "tomato" in results[0].snippet and results[1].snippet == "Another page about pizza."
    assert results[0].as_dict()["url"] == "https://pizza.example/guide"


def test_wikipedia_is_the_fallback_when_duckduckgo_has_nothing():
    calls: list[str] = []

    def opener(req, timeout=0):
        calls.append(req.full_url)
        if "duckduckgo" in req.full_url:
            return FakeResponse(b"<html><body>no results</body></html>")
        return FakeResponse(_wiki_json(["Voice agent", "Virtual assistant"]))

    results = websearch.search("voice agents", limit=2, opener=opener)
    assert len(calls) == 2 and calls[1].startswith(websearch.WIKIPEDIA_URL)
    assert [r.title for r in results] == ["Voice agent", "Virtual assistant"]
    assert results[0].url == "https://en.wikipedia.org/wiki/Voice_agent"
    assert results[0].source == "wikipedia"
    assert "About Voice agent & more" == results[0].snippet


def test_search_errors_are_clear_offline_failures():
    def offline(req, timeout=0):
        raise OSError("network is down")

    with pytest.raises(websearch.WebSearchError) as info:
        websearch.search("pizza", opener=offline)
    assert "could not be reached" in str(info.value)

    def empty(req, timeout=0):
        text = "<html></html>" if "duckduckgo" in req.full_url else "{}"
        return FakeResponse(text.encode("utf-8"))

    with pytest.raises(websearch.WebSearchError) as info:
        websearch.search("zzzz", opener=empty)
    assert "no web results" in str(info.value)

    for bad in ("", "   "):
        with pytest.raises(websearch.WebSearchError):
            websearch.search(bad, opener=empty)


def test_redirects_to_plain_http_are_refused():
    def opener(req, timeout=0):
        return FakeResponse(DDG_HTML.format(good="https%3A%2F%2Fpizza.example%2Fguide").encode(), "http://evil.test/")

    with pytest.raises(websearch.WebSearchError) as info:
        websearch.search("pizza", opener=opener)
    assert "insecure" in str(info.value) or "could not be reached" in str(info.value)


def test_recommend_query_strips_articles_and_spoken_answer_lists_picks():
    assert websearch.recommend_query("a movie") == "best movie recommendations"
    assert websearch.recommend_query("some books") == "best books recommendations"
    assert websearch.clean_query("  " + "x" * 500) == "x" * websearch.MAX_QUERY

    scored: list[str] = []

    def fake(query: str, *, limit: int = 3) -> list[websearch.Result]:
        scored.append(query)
        return [
            websearch.Result("Dune: Part Two", "https://www.imdb.com/title/tt15239678/", "A sci-fi epic. " * 20),
            websearch.Result("Arrival", "https://en.wikipedia.org/wiki/Arrival_(film)", ""),
        ]

    answer = voice.answer_web("a movie", "recommend", search_fn=fake)
    assert scored == ["best movie recommendations"]
    assert answer.startswith("Recommendations for a movie: Dune: Part Two (imdb.com) - A sci-fi epic.")
    assert "Arrival (en.wikipedia.org)" in answer
    assert len(answer) <= websearch.MAX_SPOKEN

    results = voice.answer_web("pizza", "search", search_fn=lambda q, limit=3: [])
    assert "No web results" in results


def test_spoken_answer_reports_search_failures_without_raising():
    def offline(*args, **kwargs):
        raise websearch.WebSearchError("the search service could not be reached (network is down).")

    assert voice.answer_web("pizza", "search", search_fn=offline).startswith("I could not search the web:")
    assert voice.answer_web(" ", "recommend") == "Say what you want a recommendation for."


def test_voice_phrases_route_to_web_search_and_recommendations():
    for phrase, query in (
        ("search the web for best pizza", "best pizza"),
        ("search online for free maps", "free maps"),
        ("look up free maps online", "free maps"),
        ("google free maps", "free maps"),
        ("find free maps on the web", "free maps"),
        ("check online for ferry times", "ferry times"),
    ):
        request = voice.match(phrase)
        assert request is not None, phrase
        assert (request.kind, request.query) == ("websearch", query), phrase

    for phrase, topic in (
        ("recommend a movie", "a movie"),
        ("recommend me a book", "a book"),
        ("suggest some music", "some music"),
        ("give me recommendations for books", "books"),
        ("any recommendations about tea", "tea"),
        ("what do you recommend for dinner?", "dinner"),
    ):
        request = voice.match(phrase)
        assert request is not None, phrase
        assert (request.kind, request.query) == ("recommend", topic), phrase

    assert voice.match("recommend something") is None
    assert voice.match("search the web") is None
    assert voice.match("search my memory for the budget file").kind == "memory"
    assert voice.match("look up memory foam mattresses") is None
    assert voice.match("call Maya").kind == "call"


def test_cli_search_recommend_and_web_research_are_registered_and_work(tmp_path, capsys, monkeypatch):
    picks = [
        websearch.Result("Pizza Guide", "https://pizza.example/guide", "Crisp crust."),
        websearch.Result("Pizza History", "https://en.wikipedia.org/wiki/Pizza", "Flatbread with toppings."),
    ]
    calls: list[tuple[str, int]] = []

    def fake_search(query: str, *, limit: int = 5, opener=None) -> list[websearch.Result]:
        calls.append((query, limit))
        return picks[:limit]

    monkeypatch.setattr(websearch, "search", fake_search)

    assert main(["search", "best", "pizza", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["query"] == "best pizza" and payload["results"][0]["url"] == "https://pizza.example/guide"
    assert calls[-1] == ("best pizza", 5)

    assert main(["websearch", "pizza", "--limit", "1"]) == 0
    out = capsys.readouterr().out
    assert "1. Pizza Guide" in out and "https://pizza.example/guide" in out and "Pizza History" not in out
    assert calls[-1] == ("pizza", 1)

    assert main(["recommend", "a", "movie"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("Recommendations for a movie:") and "Pizza Guide" in out
    assert calls[-1][0] == "best movie recommendations"

    assert main(["recommend", "tea", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["topic"] == "tea" and payload["query"] == "best tea recommendations"

    assert main(["research", "Pizza", "--web", "--data-dir", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "Saved dossier" in out
    saved = list((tmp_path / "research").glob("*.md"))
    assert len(saved) == 1
    text = saved[0].read_text(encoding="utf-8")
    assert "Pizza Guide" in text and "https://pizza.example/guide" in text


def test_cli_search_reports_offline_error_with_exit_code_2(capsys, monkeypatch):
    def offline(*args, **kwargs):
        raise websearch.WebSearchError("the search service could not be reached (network is down).")

    monkeypatch.setattr(websearch, "search", offline)
    assert main(["search", "pizza"]) == 2
    captured = capsys.readouterr()
    assert captured.out == "" and "could not be reached" in captured.err
    assert main(["recommend", "music"]) == 2
    assert "could not be reached" in capsys.readouterr().err


def test_research_web_flag_needs_a_search_and_reports_failure(tmp_path, capsys, monkeypatch):
    def offline(*args, **kwargs):
        raise websearch.WebSearchError("offline")

    monkeypatch.setattr(websearch, "search", offline)
    assert main(["research", "Pizza", "--web", "3", "--data-dir", str(tmp_path)]) == 2
    assert "web search failed: offline" in capsys.readouterr().err
