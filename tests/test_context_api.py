from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_context_is_accepted():
    response = client.post(
        "/v1/context",
        json={
            "scope": "merchant",
            "context_id": "m_001",
            "version": 1,
            "payload": {
                "identity": {
                    "name": "Dr. Meera",
                },
            },
            "delivered_at": "2026-04-26T10:00:00Z",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["accepted"] is True
    assert data["ack_id"] == "ack_m_001_v1"
    assert "stored_at" in data


def test_same_version_is_rejected():
    response = client.post(
        "/v1/context",
        json={
            "scope": "merchant",
            "context_id": "m_002",
            "version": 1,
            "payload": {
                "identity": {
                    "name": "Dr. Test",
                },
            },
            "delivered_at": "2026-04-26T10:00:00Z",
        },
    )

    assert response.status_code == 200

    response = client.post(
        "/v1/context",
        json={
            "scope": "merchant",
            "context_id": "m_002",
            "version": 1,
            "payload": {
                "identity": {
                    "name": "Changed",
                },
            },
            "delivered_at": "2026-04-26T11:00:00Z",
        },
    )

    assert response.status_code == 409

    data = response.json()

    assert data["accepted"] is False
    assert data["reason"] == "stale_version"
    assert data["current_version"] == 1


def test_newer_version_is_accepted():
    response = client.post(
        "/v1/context",
        json={
            "scope": "merchant",
            "context_id": "m_003",
            "version": 1,
            "payload": {
                "sales": 100,
            },
            "delivered_at": "2026-04-26T10:00:00Z",
        },
    )

    assert response.status_code == 200

    response = client.post(
        "/v1/context",
        json={
            "scope": "merchant",
            "context_id": "m_003",
            "version": 2,
            "payload": {
                "sales": 150,
            },
            "delivered_at": "2026-04-26T11:00:00Z",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["accepted"] is True
    assert data["ack_id"] == "ack_m_003_v2"


def test_invalid_scope_is_rejected():
    response = client.post(
        "/v1/context",
        json={
            "scope": "invalid",
            "context_id": "m_004",
            "version": 1,
            "payload": {},
            "delivered_at": "2026-04-26T10:00:00Z",
        },
    )

    assert response.status_code == 422