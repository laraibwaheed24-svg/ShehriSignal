
from datetime import datetime
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.services.ai_service import analyze_complaint
from backend.database import get_db
from backend.models import Complaint, ComplaintStatusHistory
from backend.schemas import ComplaintCreate
from backend.admin_auth import verify_admin
from backend.services.duplicate_service import find_similar_complaints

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


@app.post("/analyze-complaint")
def analyze(request: ComplaintCreate):

    try:
        result = analyze_complaint(
            request.title,
            request.description
        )

        return {
            "status": "success",
            "analysis": result
        }

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI complaint analysis failed."
        )


@app.post("/complaints/submit")
def submit_complaint(
    request: ComplaintCreate,
    db: Session = Depends(get_db)
):

    # Generate unique tracking ID
    tracking_id = (
        f"SHS-{datetime.now().year}-"
        f"{uuid4().hex[:8].upper()}"
    )

    # Analyze complaint using Gemini
    try:
        analysis = analyze_complaint(
            request.title,
            request.description
        )

        category = analysis.get("category", "Other")
        priority = analysis.get("priority", "Medium")
        department = analysis.get("department", "Unassigned")
        summary = analysis.get("summary", request.description)

        ai_status = "completed"

    except Exception:
        # Allow citizens to submit even if AI is unavailable
        category = "Pending Analysis"
        priority = "Pending"
        department = "Unassigned"
        summary = request.description

        ai_status = "pending"

        # Check for similar existing complaints
        similar_complaints = []

        try:
            existing_complaints = db.query(Complaint).order_by(
                Complaint.created_at.desc()
            ).limit(200).all()

            similar_complaints = find_similar_complaints(
                request.description,
                existing_complaints
            )

        except Exception:
            # Duplicate detection should not block complaint submission
            similar_complaints = []
    
    # Create complaint record
    complaint = Complaint(
        tracking_id=tracking_id,
        title=request.title,
        description=request.description,
        category=category,
        priority=priority,
        department=department,
        ai_summary=summary,
        location=request.location,
        latitude=request.latitude,
        longitude=request.longitude,
        status="Reported"
    )

    try:
        db.add(complaint)
        db.flush()

        # Record initial complaint status
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status=None,
            new_status="Reported",
            updated_by="System",
            remarks="Complaint submitted"
        )

        db.add(history)
        db.commit()

        return {
            "message": "Complaint submitted successfully",
            "tracking_id": tracking_id,
            "status": "Reported",
            "ai_status": ai_status,
            "similar_complaints": similar_complaints,
            "analysis": {
                "category": category,
                "priority": priority,
                "department": department,
                "summary": summary
            }
        }

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not save complaint. Please try again."
        )
        

@app.get("/complaints/track/{tracking_id}")
def track_complaint(
    tracking_id: str,
    db: Session = Depends(get_db)
):
    complaint = db.query(Complaint).filter(
        Complaint.tracking_id == tracking_id
    ).first()

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found. Please check your tracking ID."
        )

    return {
        "tracking_id": complaint.tracking_id,
        "title": complaint.title,
        "description": complaint.description,
        "category": complaint.category,
        "priority": complaint.priority,
        "department": complaint.department,
        "location": complaint.location,
        "status": complaint.status,
        "created_at": complaint.created_at,
        "updated_at": complaint.updated_at
    }



@app.get("/complaints/track/{tracking_id}/history")
def get_complaint_history(
    tracking_id: str,
    db: Session = Depends(get_db)
):
    complaint = db.query(Complaint).filter(
        Complaint.tracking_id == tracking_id
    ).first()

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found."
        )

    history = db.query(ComplaintStatusHistory).filter(
        ComplaintStatusHistory.complaint_id == complaint.id
    ).order_by(
        ComplaintStatusHistory.created_at.asc()
    ).all()

    return [
        {
            "old_status": item.old_status,
            "new_status": item.new_status,
            "updated_by": item.updated_by,
            "remarks": item.remarks,
            "created_at": item.created_at
        }
        for item in history
    ]


@app.get("/admin/complaints")
def get_all_complaints(
    db: Session = Depends(get_db),
    admin: str = Depends(verify_admin)
):
    complaints = db.query(Complaint).order_by(
        Complaint.created_at.desc()
    ).all()

    return [
        {
            "tracking_id": item.tracking_id,
            "title": item.title,
            "description": item.description,
            "category": item.category,
            "priority": item.priority,
            "department": item.department,
            "location": item.location,
            "latitude": item.latitude,
            "longitude": item.longitude,
            "status": item.status,
            "created_at": item.created_at
        }
        for item in complaints
    ]


@app.patch("/admin/complaints/{tracking_id}/status")
def update_complaint_status(
    tracking_id: str,
    status_data: dict,
    db: Session = Depends(get_db),
    admin: str = Depends(verify_admin)
):
    allowed_statuses = [
        "Reported",
        "Under Review",
        "In Progress",
        "Resolved"
    ]

    new_status = status_data.get("status")

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid complaint status."
        )

    complaint = db.query(Complaint).filter(
        Complaint.tracking_id == tracking_id
    ).first()

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found."
        )

    old_status = complaint.status

    if old_status == new_status:
        return {"message": "Complaint already has this status."}

    complaint.status = new_status

    history = ComplaintStatusHistory(
        complaint_id=complaint.id,
        old_status=old_status,
        new_status=new_status,
        updated_by=admin
    )

    db.add(history)
    db.commit()
    db.refresh(complaint)

    return {
        "message": "Complaint status updated successfully.",
        "tracking_id": complaint.tracking_id,
        "old_status": old_status,
        "new_status": complaint.status
    }
