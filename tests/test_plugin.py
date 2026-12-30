from importlib.metadata import entry_points

import gpt_researcher_automatio as plugin


class Reply:
    def __init__(self, status, payload):
        self.status_code, self.payload = status, payload

    def json(self):
        return self.payload


def fake(monkeypatch, status, payload, seen):
    monkeypatch.setenv("AUTOMATIO_API_KEY", "made-up")

    def post(url, **kwargs):
        seen.append((url, kwargs["json"]))
        return Reply(status, payload)

    monkeypatch.setattr(plugin.requests, "post", post)


def test_search_maps_rows_and_domains(monkeypatch):
    seen = []
    rows = [{"url": "https://example.com", "title": "T", "description": "D"}, {"url": "javascript:1"}]
    fake(monkeypatch, 200, {"success": True, "data": {"results": rows}}, seen)
    found = plugin.AutomatioSearch("q", ["example.com"]).search(5)
    assert found == [{"href": "https://example.com", "title": "T", "body": "D"}]
    assert seen == [("https://automatio.ai/api/v1/tools/web_search", {"query": "q site:example.com"})]


def test_scraper_returns_text_and_title(monkeypatch):
    fake(monkeypatch, 200, {"success": True, "data": {"content": "text", "title": "T"}}, [])
    assert plugin.AutomatioScraper("https://example.com").scrape() == ("text", [], "T")


def test_failures_return_nothing(monkeypatch):
    fake(monkeypatch, 402, {"success": False, "error": "No credits"}, [])
    assert plugin.AutomatioSearch("q").search() == []
    scraper = plugin.AutomatioScraper("https://example.com")
    assert scraper.scrape() == ("", [], "")
    assert scraper.failure_reason == "No credits"


def test_gpt_researcher_finds_the_plugin():
    from gpt_researcher.actions.retriever import get_retriever

    assert [e.name for e in entry_points(group="gpt_researcher.scrapers") if e.name == "automatio"]
    assert get_retriever("automatio") is plugin.AutomatioSearch
