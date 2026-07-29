from fastapi.testclient import TestClient
from main import app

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