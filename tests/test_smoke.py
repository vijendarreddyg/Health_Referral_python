from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_auth_protected_route_requires_token() -> None:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"


def test_fhir_metadata_is_public() -> None:
    response = client.get("/fhir/R4/metadata")
    assert response.status_code == 200
    assert response.json()["resourceType"] == "CapabilityStatement"

