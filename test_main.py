from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_index():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

def test_api_plan_validation_error():
    # Test that missing required fields return a 422 Unprocessable Entity
    response = client.post("/api/plan", json={
        "destination": "Paris"
        # Missing duration, budget, interests
    })
    assert response.status_code == 422
