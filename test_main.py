import pytest
import time
import asyncio
from types import SimpleNamespace
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)


class _FakeGeminiResponse:
    def __init__(self, text: str):
        self.text = text


class _FakeGeminiModels:
    def __init__(self, response_text: str):
        self._response_text = response_text
        self.calls = 0

    def generate_content(self, *args, **kwargs):  # pylint: disable=unused-argument
        self.calls += 1
        return _FakeGeminiResponse(self._response_text)


class _FakeGeminiClient:
    def __init__(self, response_text: str):
        self.models = _FakeGeminiModels(response_text)


@pytest.fixture()
def mock_gemini_client(monkeypatch):
    fake_json = """
    {
      "destination": "Paris",
      "summary": "A short accessible itinerary.",
      "days": [
        {
          "day_number": 1,
          "theme": "Arrival",
          "activities": [
            {"time": "Morning", "description": "Check in", "location": "Hotel"}
          ]
        }
      ]
    }
    """.strip()
    monkeypatch.setattr(main, "client", _FakeGeminiClient(fake_json))
    return main.client


@pytest.fixture(autouse=True)
def reset_shared_state(monkeypatch):
    """Isolate cache and limiter state between tests."""
    monkeypatch.setattr(main, "_itinerary_cache", main.AsyncLruCache(maxsize=256, ttl_seconds=600))
    monkeypatch.setattr(main, "rate_limiter", main.InMemoryRateLimiter(max_requests=20, window_seconds=60))
    monkeypatch.setattr(main, "MAPS_API_KEY", None)

def test_read_index():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert "content-security-policy" in response.headers


def test_cors_allows_configured_origin():
    response = client.options(
        "/api/plan",
        headers={
            "Origin": "http://localhost:8080",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code in (200, 204)
    assert response.headers.get("access-control-allow-origin") == "http://localhost:8080"


def test_cors_rejects_unlisted_origin():
    response = client.options(
        "/api/plan",
        headers={
            "Origin": "https://evil.example",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code == 400


def test_healthz_endpoint():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_location_suggest_requires_maps_key():
    response = client.get("/api/location/suggest", params={"q": "par"})
    assert response.status_code == 503


def test_resolve_gemini_api_key_prefers_env(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "env-key")
    assert main.resolve_gemini_api_key() == "env-key"


def test_resolve_gemini_api_key_from_secret_manager(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "demo-project")
    monkeypatch.setenv("GEMINI_API_KEY_SECRET", "GEMINI_API_KEY")

    class _FakeSecretManagerClient:
        def access_secret_version(self, request):
            assert request["name"] == "projects/demo-project/secrets/GEMINI_API_KEY/versions/latest"
            payload = SimpleNamespace(data=b"sm-key")
            return SimpleNamespace(payload=payload)

    def _factory():
        return _FakeSecretManagerClient()

    fake_sm = SimpleNamespace(SecretManagerServiceClient=_factory)
    monkeypatch.setattr(main, "secretmanager", fake_sm)
    assert main.resolve_gemini_api_key() == "sm-key"


def test_resolve_destination_with_invalid_place_id_raises(monkeypatch):
    monkeypatch.setattr(main, "MAPS_API_KEY", "maps-key")

    async def _fake_maps_get_json(url, params):  # pylint: disable=unused-argument
        return {"result": None}

    monkeypatch.setattr(main, "_maps_get_json", _fake_maps_get_json)
    with pytest.raises(main.HTTPException) as exc:
        asyncio.run(main.resolve_destination_for_trip("Paris", "bad-place-id"))
    assert exc.value.status_code == 400

def test_api_plan_validation_error_missing_fields():
    # Test missing required fields
    response = client.post("/api/plan", json={"destination": "Paris"})
    assert response.status_code == 422

def test_api_plan_validation_error_unknown_field():
    response = client.post(
        "/api/plan",
        json={
            "destination": "Paris",
            "duration_days": 3,
            "budget": "budget",
            "interests": ["Art"],
            "unexpected": "field",
        },
    )
    assert response.status_code == 422

def test_api_plan_validation_error_bounds():
    # Test duration out of bounds (max 14)
    response = client.post("/api/plan", json={
        "destination": "Paris",
        "duration_days": 20,
        "budget": "moderate",
        "interests": ["Food"]
    })
    assert response.status_code == 422

def test_api_plan_validation_error_budget_regex():
    # Test invalid budget option
    response = client.post("/api/plan", json={
        "destination": "Paris",
        "duration_days": 5,
        "budget": "super-cheap",
        "interests": ["Food"]
    })
    assert response.status_code == 422

def test_api_plan_success_with_mocked_gemini(mock_gemini_client):  # pylint: disable=unused-argument,redefined-outer-name
    response = client.post("/api/plan", json={
        "destination": "Paris",
        "duration_days": 3,
        "budget": "budget",
        "interests": ["Art"]
    })
    assert response.status_code == 200
    body = response.json()
    assert body["destination"] == "Paris"
    assert "days" in body


def test_api_plan_cache_hit_with_mocked_gemini(mock_gemini_client):  # pylint: disable=unused-argument,redefined-outer-name
    payload = {
        "destination": "Paris",
        "duration_days": 3,
        "budget": "budget",
        "interests": ["Art"]
    }
    r1 = client.post("/api/plan", json=payload)
    assert r1.status_code == 200
    r2 = client.post("/api/plan", json=payload)
    assert r2.status_code == 200
    assert mock_gemini_client.models.calls == 1


def test_api_plan_payload_too_large():
    response = client.post(
        "/api/plan",
        json={
            "destination": "Paris",
            "duration_days": 3,
            "budget": "budget",
            "interests": ["Art"],
            "additional_constraints": "x" * 20000,
        },
    )
    assert response.status_code == 413


def test_api_plan_rate_limit_enforced(monkeypatch):
    fake_json = """
    {
      "destination": "Paris",
      "summary": "A short accessible itinerary.",
      "days": [{"day_number": 1, "theme": "Arrival", "activities": [{"time": "Morning", "description": "Check in", "location": "Hotel"}]}]
    }
    """.strip()
    monkeypatch.setattr(main, "client", _FakeGeminiClient(fake_json))
    monkeypatch.setattr(main, "rate_limiter", main.InMemoryRateLimiter(max_requests=1, window_seconds=60))

    payload = {
        "destination": "Paris",
        "duration_days": 3,
        "budget": "budget",
        "interests": ["Art"],
    }
    first = client.post("/api/plan", json=payload)
    assert first.status_code == 200
    second = client.post("/api/plan", json=payload)
    assert second.status_code == 429


def test_cache_ttl_expiry_triggers_regeneration(monkeypatch):
    fake_json = """
    {
      "destination": "Paris",
      "summary": "A short accessible itinerary.",
      "days": [{"day_number": 1, "theme": "Arrival", "activities": [{"time": "Morning", "description": "Check in", "location": "Hotel"}]}]
    }
    """.strip()
    fake_client = _FakeGeminiClient(fake_json)
    monkeypatch.setattr(main, "client", fake_client)
    monkeypatch.setattr(main, "_itinerary_cache", main.AsyncLruCache(maxsize=256, ttl_seconds=1))

    payload = {
        "destination": "Paris",
        "duration_days": 3,
        "budget": "budget",
        "interests": ["Art"],
    }
    r1 = client.post("/api/plan", json=payload)
    assert r1.status_code == 200
    assert fake_client.models.calls == 1
    time.sleep(1.1)
    r2 = client.post("/api/plan", json=payload)
    assert r2.status_code == 200
    assert fake_client.models.calls == 2
