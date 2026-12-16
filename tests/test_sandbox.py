from fastapi.testclient import TestClient

from app.main import app
from app.security import generate_hmac_signature

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_hmac_signature_deterministic():
    payload = {"id": "evt_123", "amount": 500}
    sig1 = generate_hmac_signature(payload, "secret_key")
    sig2 = generate_hmac_signature({"amount": 500, "id": "evt_123"}, "secret_key")
    assert sig1.startswith("sha256=")
    assert sig1 == sig2


def test_webhook_simulation_unreachable_target_returns_502_gracefully():
    req = {
        "prospect_name": "Acme Corp",
        "event_type": "payment.succeeded",
        "target_url": "http://127.0.0.1:9999",
        "webhook_secret": "whsec_test",
        "custom_payload": {"amount": 1000},
    }
    response = client.post("/webhooks/simulate", json=req)
    assert response.status_code == 200
    data = response.json()
    assert data["prospect_name"] == "Acme Corp"
    assert data["delivery_status_code"] == 502
    assert "verify_webhook" in data["sdk_snippets"]["python_verification"]
