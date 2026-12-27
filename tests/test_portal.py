import pytest

from app import app

VALID = {
    "name": "Test Student",
    "reg_no": "FA23-BSE-000",
    "title": "Docker Lab",
    "url": "https://github.com/example/project",
}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    return app.test_client()


def test_valid_submission_is_saved(client):
    response = client.post("/submit", data=VALID)
    assert response.status_code == 302
    assert b"Test Student" in client.get("/").data


def test_missing_registration_number_is_rejected(client):
    response = client.post("/submit", data={**VALID, "reg_no": ""})
    assert response.status_code == 400
    assert b"Registration number is required" in response.data
    assert b"Test Student" not in client.get("/").data


def test_invalid_url_is_rejected(client):
    response = client.post("/submit", data={**VALID, "url": "not-a-url"})
    assert response.status_code == 400
    assert b"Invalid submission URL" in response.data
    assert b"Test Student" not in client.get("/").data
