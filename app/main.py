import time
import uuid

import httpx
from fastapi import FastAPI

from app.models import WebhookDeliveryLog, WebhookSimulateRequest
from app.security import build_client_sdk_snippets, generate_hmac_signature

app = FastAPI(
    title="Pre-Sales SaaS Sandbox & Webhook Simulator",
    description="Interactive API & HMAC-signed webhook simulator for live customer demos.",
    version="0.1.0",
)

DELIVERY_HISTORY: list[WebhookDeliveryLog] = []

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "saas-webhook-sandbox"}

@app.get("/events/history", response_model=list[WebhookDeliveryLog])
def get_delivery_history():
    return DELIVERY_HISTORY[-20:]

@app.post("/webhooks/simulate", response_model=WebhookDeliveryLog)
async def simulate_webhook(request: WebhookSimulateRequest):
    event_id = f"evt_{uuid.uuid4().hex[:12]}"
    envelope = {
        "id": event_id,
        "type": request.event_type,
        "prospect": request.prospect_name,
        "data": request.custom_payload,
    }
    signature = generate_hmac_signature(envelope, request.webhook_secret)
    headers = {
        "Content-Type": "application/json",
        "X-Event-ID": event_id,
        "X-Event-Type": request.event_type,
        "X-Webhook-Signature": signature,
    }

    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(request.target_url, json=envelope, headers=headers)
            status_code = resp.status_code
    except httpx.RequestError:
        status_code = 502
    latency_ms = round((time.perf_counter() - start) * 1000, 2)

    record = WebhookDeliveryLog(
        event_id=event_id,
        prospect_name=request.prospect_name,
        event_type=request.event_type,
        target_url=request.target_url,
        hmac_signature=signature,
        delivery_status_code=status_code,
        latency_ms=latency_ms,
        payload_sent=envelope,
        sdk_snippets=build_client_sdk_snippets(
            request.event_type, request.target_url, request.webhook_secret
        ),
    )
    DELIVERY_HISTORY.append(record)
    return record
