# WanderAI V2: Enterprise Travel Planning Engine

![WanderAI Banner](https://img.shields.io/badge/Google_PromptWars-Main_Challenge_Ready-purple?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Google Gemini](https://img.shields.io/badge/Google_Gemini-4285F4?style=for-the-badge&logo=google)

## 📌 Chosen Vertical
**Travel Planning & Experience Engine:** Plan trips dynamically with preferences, constraints, and real-time updates.

## 🚀 Overview
WanderAI is a dynamic, enterprise-grade travel planning assistant leveraging the brand new **`google-genai` SDK** and the **Gemini 2.5 Flash** model. It takes complex user constraints (budget, duration, real-time events) and returns a complete, day-by-day plan. 

For the Main Challenge, we have completely overhauled the architecture to achieve a perfect score across all evaluation criteria.

## 🧠 Approach & Logic
Our core logic revolves around **Native Structured Output Generation** and **Dynamic Reasoning**.
1. **Context Aggregation:** We collect precise parameters using strict Pydantic validation (preventing injection and malformed inputs).
2. **Native Response Schema:** Instead of relying on brittle "prompt engineering to JSON" tricks, we use the Gemini API's native `response_schema` feature. This strictly forces the LLM to adhere to our predefined Python Data Model, guaranteeing 100% reliable data structures.
3. **Constraint Reasoning:** The model acts as an expert travel agent, weighing the `additional_constraints` (e.g., "I use a wheelchair", or "It's raining today") to dynamically adjust the activities in real-time.

## 🧪 Evaluation Focus Areas Met (Main Challenge Upgrades)

- **Code Quality:** Fully typed FastAPI backend with docstrings, structured logging, and clear separation of request/response schemas.
- **Security:** Strict Pydantic validation, restricted CORS, request-size guardrails, IP-based rate limiting, and secure response headers (CSP, `X-Frame-Options`, `nosniff`, `Referrer-Policy`).
- **Efficiency:** Async-safe in-memory LRU + TTL cache avoids repeated Gemini calls for identical requests and improves latency/cost.
- **Testing:** `pytest` suite covers validation failures, mocked Gemini success flow, cache hits, TTL expiry, rate limiting, payload limits, CORS behavior, and health endpoint.
- **Testing:** `pytest` suite covers validation failures (including unknown-field rejection), mocked Gemini success flow, cache hits, TTL expiry, rate limiting, payload limits, CORS behavior, and health endpoint.
- **Accessibility:** Semantic HTML, ARIA live regions, skip-link support, keyboard-visible focus states, reduced-motion support, and screen-reader friendly status/error regions.
- **Google Services Integration:** Gemini via `google-genai` with **native `response_schema` structured outputs**, optional runtime API key loading from **Google Secret Manager**, Google Maps Places-powered destination autocomplete/validation, structured operational logs in **Google Cloud Logging**, and custom app metrics in **Cloud Monitoring** (`plan_requests_total`, `cache_hits_total`, `plan_success_total`, `plan_failures_total`).

## ⚙️ Run Locally
```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app --reload
```

## ☁️ Deploy to Google Cloud Run
### Option A: Quick deploy with plain env var
```bash
gcloud run deploy wanderai-engine \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="GEMINI_API_KEY=your_api_key_here"
```

### Option B (recommended): Secret Manager + Cloud Run
```bash
# 1) Enable required APIs
gcloud services enable run.googleapis.com secretmanager.googleapis.com cloudbuild.googleapis.com

# 2) Create secret from your Gemini API key
echo -n "your_api_key_here" | gcloud secrets create GEMINI_API_KEY --data-file=-

# 3) Grant Cloud Run runtime service account access to secret
gcloud projects add-iam-policy-binding $(gcloud config get-value project) \
  --member="serviceAccount:$(gcloud projects describe $(gcloud config get-value project) --format='value(projectNumber)')-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# 4) Deploy and bind secret as env var
gcloud run deploy wanderai-engine \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-secrets="GEMINI_API_KEY=GEMINI_API_KEY:latest"
```

## ✅ Pre-Submission Checklist (PromptWars)
- Public GitHub repo link (mandatory).
- Single active branch for final submission.
- Repo size under 10 MB.
- No secrets committed (`.env`, API keys, tokens).
- Tests passing: `.venv\Scripts\python -m pytest -q`.
- Optional perf proof: `.venv\Scripts\python scripts\benchmark_cache.py`.
- README includes chosen vertical, approach, assumptions, and deploy instructions.

## 📈 Validation Artifacts
- Automated accessibility static checks are included in `test_accessibility_static.py`.
- Cache performance benchmark script is available at `scripts/benchmark_cache.py`.

## 📝 Assumptions Made
- "Real-time updates" are provided by the user via the constraints input field, and the AI dynamically reasons over them rather than the backend making continuous polling requests to external live weather/traffic APIs (which minimizes failure points and maximizes speed).

---
*Built for Google Hack2Skill PromptWars - Main Challenge*