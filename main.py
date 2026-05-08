import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

app = FastAPI(title="Travel Planning Engine")

# Configure Gemini API
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    client = genai.Client(api_key=API_KEY)
else:
    client = None
    print("WARNING: GEMINI_API_KEY not found in environment variables.")

class TripRequest(BaseModel):
    destination: str
    duration_days: int
    budget: str
    interests: list[str]
    additional_constraints: str = ""

@app.get("/")
async def read_index():
    return FileResponse("static/index.html")

@app.post("/api/plan")
async def generate_plan(request: TripRequest):
    if not API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API Key not configured")

    prompt = f"""
    You are an expert travel planner. Create a detailed {request.duration_days}-day itinerary for {request.destination}.
    Budget level: {request.budget}.
    Primary interests: {', '.join(request.interests)}.
    Additional constraints: {request.additional_constraints}.

    Respond ONLY with a valid JSON object matching this structure:
    {{
        "destination": "Name of destination",
        "summary": "A short engaging summary of the trip",
        "days": [
            {{
                "day_number": 1,
                "theme": "Theme of the day",
                "activities": [
                    {{
                        "time": "Morning/Afternoon/Evening",
                        "description": "What to do",
                        "location": "Specific place name"
                    }}
                ]
            }}
        ]
    }}
    """
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        # Clean up response to extract pure JSON
        response_text = response.text
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].strip()

        return json.loads(response_text)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

app.mount("/", StaticFiles(directory="static"), name="static")
