"""Quick local smoke tests that do not require MySQL."""
from app import app

client = app.test_client()

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["success"] is True

def test_games():
    response = client.get("/api/games")
    data = response.get_json()
    assert response.status_code == 200
    assert data["success"] is True
    assert data["count"] == len(data["games"])
    assert data["count"] >= 1

def test_default_recommendations():
    response = client.get("/api/recommendations?limit=3")
    data = response.get_json()
    assert response.status_code == 200
    assert data["success"] is True
    assert len(data["recommendations"]) == 3

def test_content_recommendations():
    response = client.get("/api/recommendations?game_id=1&limit=5")
    data = response.get_json()
    assert response.status_code == 200
    assert data["method"] == "TF-IDF content-based similarity"
    assert len(data["recommendations"]) == 5
    assert all(game["id"] != 1 for game in data["recommendations"])

if __name__ == "__main__":
    for test in (test_health, test_games, test_default_recommendations, test_content_recommendations):
        test()
        print(f"PASS: {test.__name__}")
