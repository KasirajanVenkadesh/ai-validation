import requests

BASE = "https://jsonplaceholder.typicode.com"


def test_get_post():
    response = requests.get(f"{BASE}/posts/1", timeout=10)
    assert response.status_code == 200
    assert response.json()["id"] == 1
    
    
def test_missing_post_returns_404():
    response = requests.get(f"{BASE}/posts/99999", timeout=10)
    assert response.status_code == 404


def test_list_has_100_posts():
    response = requests.get(f"{BASE}/posts", timeout=10)
    assert len(response.json()) == 100


def test_create_post():
    payload = {"title": "x", "body": "y", "userId": 1}
    response = requests.post(f"{BASE}/posts", json=payload, timeout=10)
    assert response.status_code == 201