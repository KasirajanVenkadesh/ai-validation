import pytest
import requests

BASE = "https://jsonplaceholder.typicode.com"


@pytest.mark.parametrize("post_id", [1, 2, 3, 50, 100])
def test_existing_posts(post_id):
    response = requests.get(f"{BASE}/posts/{post_id}", timeout=10)
    assert response.status_code == 200
    assert response.json()["id"] == post_id


@pytest.mark.parametrize("post_id", [0, 101, 99999])
def test_missing_posts(post_id):
    response = requests.get(f"{BASE}/posts/{post_id}", timeout=10)
    assert response.status_code == 404