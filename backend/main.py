
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.services.ai_service import analyze_complaint

app = FastAPI(
    title="ShehriSignal API",
    description="AI-powered Civic Complaint Management System",
    version="1.0.0"
)


class ComplaintRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=10, max_length=3000)


@app.get("/")
def home():
    return {
        "message": "Welcome to ShehriSignal API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "ShehriSignal"
    }


@app.post("/analyze-complaint")
def analyze(request: ComplaintRequest):

    try:
        result = analyze_complaint(
            request.title,
            request.description
        )

        return {
            "status": "success",
            "analysis": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI complaint analysis failed."
        )
