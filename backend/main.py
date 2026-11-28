
from fastapi import FastAPI

app = FastAPI(
    title="ShehriSignal API",
    description="AI-powered Civic Complaint Management System",
    version="1.0.0"
)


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

