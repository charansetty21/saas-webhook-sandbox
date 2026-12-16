<< 'EOF' > README.md
# Pre-Sales SaaS Sandbox & Webhook Simulator

An interactive **Pre-Sales Customer Engineering** sandbox built with **FastAPI**, **Streamlit**, and **Python**. It enables Solutions Engineers to run live API demos, dispatch HMAC-SHA256 signed webhooks, inspect delivery latency, and auto-generate copy-pasteable verification SDK code for prospective clients.

## Business Problem
During technical sales evaluations, prospective engineering teams want to test webhook security, payload schemas, and latency before signing a contract. Setting up custom Proof-of-Concept (PoC) environments for every prospect slows down deals. This sandbox provides a self-contained demo platform out of the box.

## Architecture
```text
Streamlit Demo UI ─▶ FastAPI (/webhooks/simulate) ─▶ HMAC-SHA256 Signer ─▶ Live Target URL + SDK Generator
```

## Quickstart Setup
1. **Start the FastAPI Backend:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   python -m pip install -r requirements.txt
   python -m uvicorn app.main:app --reload
   ```
2. **Launch the Pre-Sales Demo Dashboard (in a second terminal):**
   ```bash
   source venv/bin/activate
   streamlit run dashboard/streamlit_app.py
   ```

## Running Tests & Linter
```bash
ruff check app/ tests/ dashboard/
pytest -v
```
EOF
