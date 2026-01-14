"""Basic tests for schedule endpoints (focus on auth & firebase availability)."""
import requests
import os

API_BASE = os.getenv("API_BASE", "http://localhost:8000/v1")

def test_schedule_requires_auth():
    url = f"{API_BASE}/events/fake-event-id/schedule"
    r = requests.get(url)
    # Without auth should be 401 or 503 depending on firebase init
    assert r.status_code in (401, 503)

def test_schedule_put_requires_auth():
    url = f"{API_BASE}/events/fake-event-id/schedule"
    r = requests.put(url, json={"items": []})
    assert r.status_code in (401, 503)