"""Render readiness, public playground and API-key integration (no network)."""
import pytest
from fastapi.testclient import TestClient
from cf_bypasser.server.app import create_app
from cf_bypasser.server import routes
from cf_bypasser.core.bypasser import CFBypasser


@pytest.mark.parametrize("token", ["", "test-secret"])
def test_public_ui_and_health_with_optional_auth(monkeypatch, token):
    monkeypatch.setenv("CF_AUTH_TOKEN", token)
    with TestClient(create_app()) as client:
        assert client.get("/").url.path == "/playground"
        page = client.get("/playground")
        assert page.status_code == 200
        assert "Send request" in page.text
        assert "https://t.me/Lord_Vasudev_Krishna" in page.text
        assert "https://t.me/SECRECT_BOT_UPDATES" in page.text
        assert "test-secret" not in page.text
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.get("/docs").status_code == 200
        schema = client.get("/openapi.json").json()
        if token:
            assert schema["components"]["securitySchemes"]["APIKeyHeader"]["name"] == "x-auth-token"
        # Root mirroring must never bypass authentication via the home exemption.
        expected = 401 if token else 400
        assert client.get("/", headers={"x-hostname": "127.0.0.1"}).status_code == expected
        assert client.get("/browsers").status_code == (401 if token else 200)


def test_readiness_reports_unavailable_pool(monkeypatch):
    monkeypatch.delenv("CF_AUTH_TOKEN", raising=False)
    with TestClient(create_app()) as client:
        monkeypatch.setattr(routes.global_bypasser.pool, "stats", lambda: {"available": 0, "busy": 0})
        assert client.get("/healthz").status_code == 503
        monkeypatch.setattr(routes, "global_bypasser", None)
        assert client.get("/healthz").json() == {"status": "starting"}


def test_playground_api_request_with_key(monkeypatch):
    monkeypatch.setenv("CF_AUTH_TOKEN", "test-secret")
    monkeypatch.setattr(routes, "is_safe_url", lambda url: True)

    async def cookies(self, url, proxy=None, bypass_cache=False):
        return {"cookies": {"sample": "cookie"}, "user_agent": "test-agent"}

    monkeypatch.setattr(CFBypasser, "get_or_generate_cookies", cookies)
    with TestClient(create_app()) as client:
        api = "/cookies?url=https%3A%2F%2Fexample.com"
        assert client.get(api).status_code == 401
        response = client.get(api, headers={"x-auth-token": "test-secret"})
        assert response.json() == {"cookies": {"sample": "cookie"}, "user_agent": "test-agent"}
