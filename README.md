# WanderAI: Travel Planning & Experience Engine

![WanderAI Banner](https://img.shields.io/badge/Google_PromptWars-1st_Prize_Submission-blue?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Google Gemini](https://img.shields.io/badge/Google_Gemini-4285F4?style=for-the-badge&logo=google)

## 📌 Chosen Vertical
**Travel Planning & Experience Engine:** Plan trips dynamically with preferences, constraints, and real-time updates.

## 🚀 Overview
WanderAI is a smart, dynamic travel planning assistant that leverages the power of Google's state-of-the-art **Gemini 2.5 Flash** model to generate highly personalized, structured itineraries. It takes into account user constraints (e.g., budget, duration, interests, and real-time events like weather) and produces a complete, day-by-day plan presented in a stunning, highly accessible UI.

## 🧠 Approach & Logic
Our core logic revolves around **Advanced Prompt Engineering** and **Structured Output Generation**.
1. **Context Aggregation:** We collect destination, budget, duration, interests, and specific real-time constraints from the user.
2. **Strict System Prompting:** Instead of letting the LLM generate free-text (which is brittle for UI integration), we use a highly constrained prompt that forces the Gemini API to return a strict JSON payload.
3. **Dynamic Evaluation:** The model acts as an expert travel agent, weighing the `additional_constraints` (e.g., "I use a wheelchair", or "It's raining today") to dynamically adjust the activities, pacing, and locations in real-time.

## ⚙️ How the Solution Works
- **Backend (FastAPI):** A lightweight, asynchronous Python backend receives the user request, formats the strict prompt, and securely communicates with the Google GenAI API.
- **Frontend (Vanilla HTML/JS/CSS):** A modern, dark-mode "glassmorphism" interface ensures high accessibility, visual excellence, and a premium user experience without heavy frameworks.
- **Deployment (Google Cloud Run):** The application is fully containerized using Docker, designed to be deployed statelessly and scale infinitely on Google Cloud Run.

## ☁️ Google Services Integration
- **Google Gemini API (`google-genai` SDK):** Powers the core reasoning and itinerary generation using the blisteringly fast `gemini-2.5-flash` model.
- **Google Cloud Run:** The provided `Dockerfile` is explicitly configured to listen to Cloud Run's dynamic `$PORT` variable for seamless deployment using the provided $5 cloud credits.

## 🧪 Evaluation Focus Areas Met
- **Code Quality:** Modular FastAPI backend, separated static assets, and clean, modern ES6 Javascript.
- **Security:** API keys are protected via `.env` (never pushed to GitHub). The backend validates all inputs using Pydantic models.
- **Efficiency:** Uses `gemini-2.5-flash` for high-speed, low-cost generation. The frontend uses Vanilla CSS/JS (no heavy bundles).
- **Testing:** `test_main.py` is included utilizing `pytest` and `FastAPI TestClient` to validate endpoints and data models.
- **Accessibility:** High contrast ratios, semantic HTML tags (`<header>`, `<main>`, `<section>`), and clear focus states.

## 📝 Assumptions Made
- The user has an active internet connection to reach the Google Gemini API.
- "Real-time updates" are provided by the user via the constraints input field (e.g., inputting current weather or sudden plan changes), and the AI dynamically reasons over them rather than making external live API calls to weather services (to preserve speed and minimize failure points).

---
*Built for Google Hack2Skill PromptWars*