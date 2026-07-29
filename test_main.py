import fakeredis
import pytest
from fastapi.testclient import TestClient
import main
from main import app

# Use fakeredis so tests run without a live Redis server
@pytest.fixture(autouse=True)
def patch_redis(monkeypatch):
    fake = fakeredis.FakeRedis(decode_responses=True)
    monkeypatch.setattr(main, "cache", fake)
    yield fake

client = TestClient(app)

def test_create_short_url():
    response = client.post("/shorten", json={"url": "https://www.example.com"})
    assert response.status_code == 200
    assert "short_url" in response.json()
    assert response.json()["original_url"] == "https://www.example.com/"

def test_redirect_url():
    # First, create a URL
    post_response = client.post("/shorten", json={"url": "https://www.example.com"})
    short_id = post_response.json()["short_url"].split("/")[-1]
    
    # Then, test the redirect resolution
    get_response = client.get(f"/{short_id}")
    assert get_response.status_code == 200
    assert get_response.json()["redirect_to"] == "https://www.example.com/"

def test_invalid_url():
    response = client.post("/shorten", json={"url": "not-a-url"})
    assert response.status_code == 422 # Pydantic validation error

def test_analytics_click_count():
    # Shorten a URL
    post_response = client.post("/shorten", json={"url": "https://analytics.example.com"})
    short_id = post_response.json()["short_url"].split("/")[-1]

    # Click it twice
    client.get(f"/{short_id}")
    client.get(f"/{short_id}")

    # Check analytics
    analytics = client.get(f"/analytics/{short_id}")
    assert analytics.status_code == 200
    data = analytics.json()
    assert data["short_id"] == short_id
    assert data["original_url"] == "https://analytics.example.com/"
    assert data["click_count"] == 2

def test_analytics_not_found():
    response = client.get("/analytics/notexist")
    assert response.status_code == 404

def test_redirect_not_found():
    response = client.get("/doesnotexist123")
    assert response.status_code == 404