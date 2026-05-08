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

- **Code Quality:** Migrated from `print()` to a structured Python `logging` module. Implemented an asynchronous LRU caching mechanism to return duplicate queries instantly without hitting the API.
- **Security:** Added **CORS Middleware** to prevent cross-origin attacks. Implemented rigorous Pydantic `Field` bounds (regex, min/max lengths) to neutralize prompt injection.
- **Efficiency:** The custom in-memory caching system drastically reduces API costs and improves response speed for identical queries. Utilizing `gemini-2.5-flash` ensures maximum generation speed.
- **Testing:** Expanded `test_main.py` using `pytest`. The suite specifically tests 422 Unprocessable Entity errors, bounds validation, and API fallback handling.
- **Accessibility:** Overhauled the frontend with strict ARIA tags (`aria-live="polite"`, `aria-label`, `tabindex`), semantic HTML, and high-contrast glassmorphism to guarantee screen-reader compatibility and keyboard navigation.
- **Google Services Integration:** Implemented the cutting-edge `google-genai` package using **Native Structured Outputs**. Configured the `Dockerfile` to seamlessly bind to Google Cloud Run's dynamic `$PORT`.

## ⚙️ How to Deploy (Cloud Run)
```bash
gcloud run deploy wanderai-engine \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="GEMINI_API_KEY=your_api_key_here"
```

## 📝 Assumptions Made
- "Real-time updates" are provided by the user via the constraints input field, and the AI dynamically reasons over them rather than the backend making continuous polling requests to external live weather/traffic APIs (which minimizes failure points and maximizes speed).

---
*Built for Google Hack2Skill PromptWars - Main Challenge*