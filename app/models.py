from typing import Any, Literal

from pydantic import BaseModel, Field

EventType = Literal[
    "payment.succeeded",
    "payment.failed",
    "test.run.completed",
    "subscription.renewed",
]

class WebhookSimulateRequest(BaseModel):
    prospect_name: str = Field(..., json_schema_extra={"example": "FinTech Global"})
    event_type: EventType = Field(..., json_schema_extra={"example": "payment.succeeded"})
    target_url: str = Field(
        default="https://httpbin.org",
        json_schema_extra={"example": "https://httpbin.org"},
    )
    webhook_secret: str = Field(
        default="whsec_demo_secret_123",
        json_schema_extra={"example": "whsec_demo_secret_123"},
    )
    custom_payload: dict[str, Any] = Field(
        default_factory=lambda: {"amount": 49900, "currency": "INR", "order_id": "ord_98765"}
    )

class WebhookDeliveryLog(BaseModel):
    event_id: str
    prospect_name: str
    event_type: str
    target_url: str
    hmac_signature: str
    delivery_status_code: int
    latency_ms: float
    payload_sent: dict[str, Any]
    sdk_snippets: dict[str, str]
