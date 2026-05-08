import os
import json
import logging
import hashlib
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, constr
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Structured Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

load_dotenv()

app = FastAPI(title="WanderAI Experience Engine", version="2.0")

# 2. CORS Security
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to specific domains
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Configure Gemini API
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    client = genai.Client(api_key=API_KEY)
    logger.info("Gemini API Client configured successfully.")
else:
    client = None
    logger.warning("GEMINI_API_KEY not found in environment variables.")

# 3. Strict Input Validation (Security)
class TripRequest(BaseModel):
    destination: str = Field(..., min_length=2, max_length=100, description="Destination city or country")
    duration_days: int = Field(..., ge=1, le=14, description="Duration of the trip in days (1-14)")
    budget: str = Field(..., pattern="^(budget|moderate|luxury)$", description="Budget level")
    interests: List[str] = Field(..., max_length=10, description="List of interests (max 10)")
    additional_constraints: str = Field("", max_length=500, description="Real-time constraints like weather or accessibility")

# Response Schemas for Native Gemini Structured Output
class Activity(BaseModel):
    time: str = Field(description="Time of day (e.g., Morning, 10:00 AM)")
    description: str = Field(description="Description of the activity")
    location: str = Field(description="Specific location name")

class DailyPlan(BaseModel):
    day_number: int
    theme: str = Field(description="Theme for the day")
    activities: List[Activity]

class TripItinerary(BaseModel):
    destination: str
    summary: str = Field(description="Engaging trip summary including constraints handled")
    days: List[DailyPlan]

# 4. In-Memory Cache for Efficiency
_itinerary_cache = {}

def get_cache_key(request: TripRequest) -> str:
    # Hash the request parameters to create a unique cache key
    key_string = f"{request.destination}_{request.duration_days}_{request.budget}_{','.join(request.interests)}_{request.additional_constraints}"
    return hashlib.md5(key_string.encode()).hexdigest()

@app.get("/")
async def read_index():
    return FileResponse("static/index.html")

@app.post("/api/plan")
async def generate_plan(request: TripRequest):
    if not client:
        logger.error("Attempted to call API without configured API Key.")
        raise HTTPException(status_code=500, detail="Gemini API Key not configured")

    # Check Cache
    cache_key = get_cache_key(request)
    if cache_key in _itinerary_cache:
        logger.info(f"Cache hit for {request.destination}")
        return _itinerary_cache[cache_key]

    logger.info(f"Generating new itinerary for {request.destination} ({request.duration_days} days)")

    prompt = f"""
    You are an expert travel planner. Create a highly detailed {request.duration_days}-day itinerary for {request.destination}.
    Budget level: {request.budget}.
    Primary interests: {', '.join(request.interests)}.
    CRITICAL Real-Time Constraints: {request.additional_constraints if request.additional_constraints else 'None'}.
    
    You MUST account for the real-time constraints in your planning and mention how you adapted the itinerary in the summary.
    """
    
    try:
        # 5. Native Structured Outputs
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TripItinerary,
            ),
        )
        
        # The SDK guarantees the output matches our Pydantic schema
        result = json.loads(response.text)
        
        # Store in cache
        _itinerary_cache[cache_key] = result
        return result
    
    except Exception as e:
        logger.error(f"Gemini API Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate plan: {str(e)}")

app.mount("/", StaticFiles(directory="static"), name="static")
