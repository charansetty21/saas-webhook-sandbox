import json

import httpx
import streamlit as st

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(page_title="Pre-Sales SaaS Webhook Sandbox", page_icon="🚀", layout="wide")

st.title("🚀 Enterprise SaaS Sandbox & Webhook Simulator")
st.caption("Pre-Sales Customer Engineering Demo Environment — Simulate signed webhook events & generate client SDK snippets.")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Configure Prospect Demo Event")
    prospect_name = st.text_input("Prospect / Client Name", value="FinTech Global")
    event_type = st.selectbox(
        "Event Type",
        ["payment.succeeded", "payment.failed", "test.run.completed", "subscription.renewed"],
    )
    target_url = st.text_input("Target Webhook Endpoint URL", value="https://httpbin.org")
    webhook_secret = st.text_input("Signing Secret", value="whsec_demo_secret_123", type="password")
    raw_payload = st.text_area(
        "Custom JSON Payload",
        value='{"amount": 49900, "currency": "INR", "order_id": "ord_98765"}',
        height=110,
    )

    if st.button("⚡ Dispatch Signed Webhook", type="primary", use_container_width=True):
        try:
            parsed_payload = json.loads(raw_payload)
            req_body = {
                "prospect_name": prospect_name,
                "event_type": event_type,
                "target_url": target_url,
                "webhook_secret": webhook_secret,
                "custom_payload": parsed_payload,
            }
            resp = httpx.post(f"{API_BASE}/webhooks/simulate", json=req_body, timeout=10.0)
            st.session_state["last_result"] = resp.json()
        except json.JSONDecodeError:
            st.error("Invalid JSON in Custom Payload.")
        except httpx.RequestError as exc:
            st.error(f"FastAPI backend unreachable at {API_BASE}. Start uvicorn first. ({exc})")

with col2:
    st.subheader("2. Live Delivery & Client SDK Handoff")
    result = st.session_state.get("last_result")
    if result:
        m1, m2, m3 = st.columns(3)
        m1.metric("HTTP Status", result["delivery_status_code"])
        m2.metric("Latency", f"{result['latency_ms']} ms")
        m3.metric("Event ID", result["event_id"])

        st.text_input("Generated X-Webhook-Signature", value=result["hmac_signature"], disabled=True)

        tab1, tab2, tab3 = st.tabs(["Python Verification SDK", "cURL Replay", "Envelope Sent"])
        with tab1:
            st.code(result["sdk_snippets"]["python_verification"], language="python")
        with tab2:
            st.code(result["sdk_snippets"]["curl_replay"], language="bash")
        with tab3:
            st.json(result["payload_sent"])
    else:
        st.info("Click **Dispatch Signed Webhook** on the left to simulate a live customer integration.")
