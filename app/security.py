import hashlib
import hmac
import json
from typing import Any


def generate_hmac_signature(payload: dict[str, Any], secret: str) -> str:
    """Generate a production-standard HMAC-SHA256 webhook signature."""
    canonical_json = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    digest = hmac.new(
        key=secret.encode("utf-8"),
        msg=canonical_json.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).hexdigest()
    return f"sha256={digest}"

def build_client_sdk_snippets(event_type: str, target_url: str, secret: str) -> dict[str, str]:
    """Auto-generate copy-pasteable verification code for prospect developers."""
    python_snippet = f'''import hmac, hashlib

def verify_webhook(raw_body: bytes, signature_header: str) -> bool:
    expected = "sha256=" + hmac.new(
        b"{secret}", raw_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature_header)'''

    curl_snippet = f'''curl -X POST "{target_url}" \\
  -H "Content-Type: application/json" \\
  -H "X-Event-Type: {event_type}" \\
  -H "X-Webhook-Signature: sha256=<computed_hmac>" \\
  -d '{{"event": "{event_type}", "status": "verified"}}' '''

    return {"python_verification": python_snippet, "curl_replay": curl_snippet}
