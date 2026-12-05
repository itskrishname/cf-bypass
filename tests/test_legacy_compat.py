import json

import pytest
from fastapi.testclient import TestClient
from cf_bypasser.server.app import create_app
from cf_bypasser.core.bypasser import CFBypasser


@pytest.fixture
def legacy_api(monkeypatch):
    monkeypatch.delenv("CF_AUTH_TOKEN", raising=False)

    async def fake_html(self, url, proxy=None, bypass_cache=False):
        return {"html": "<html>sample</html>", "cookies": {"sample": "value"},
                "user_agent": "test-UA", "url": url}

    monkeypatch.setattr(CFBypasser, "get_or_generate_html", fake_html)
    with TestClient(create_app()) as client:
        yield client


@pytest.mark.parametrize("enabled", ["true", "false"])
def test_optional_legacy_headers(legacy_api, monkeypatch, enabled):
    monkeypatch.setenv("CF_LEGACY_HTML_HEADERS", enabled)
    response = legacy_api.get("/html", params={"url": "https://example.com"})
    assert response.status_code == 200
    assert response.text == "<html>sample</html>"
    assert response.headers["x-cf-bypasser-user-agent"] == "test-UA"
    if enabled == "true":
        assert json.loads(response.headers["cookies"]) == {"sample": "value"}
        assert response.headers["user_agent"] == "test-UA"
    else:
        assert "cookies" not in response.headers
        assert "user_agent" not in response.headers


def test_legacy_headers_visible_to_browser_clients(legacy_api, monkeypatch):
    monkeypatch.setenv("CF_LEGACY_HTML_HEADERS", "true")
    response = legacy_api.get("/html", params={"url": "https://example.com"},
                              headers={"Origin": "https://app.example.com"})
    exposed = response.headers["access-control-expose-headers"].lower().split(", ")
    assert {"cookies", "user_agent"} <= set(exposed)


def test_large_legacy_cookie_header_is_bounded(legacy_api, monkeypatch):
    monkeypatch.setenv("CF_LEGACY_HTML_HEADERS", "true")

    async def huge_html(self, url, proxy=None, bypass_cache=False):
        return {"html": "sample", "cookies": {"large": "x" * 9000}, "user_agent": "UA", "url": url}

    monkeypatch.setattr(CFBypasser, "get_or_generate_html", huge_html)
    response = legacy_api.get("/html", params={"url": "https://example.com"})
    assert response.status_code == 502
    assert "/cookies" in response.json()["detail"]
