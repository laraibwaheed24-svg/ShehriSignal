
from pydantic import BaseModel, Field
from typing import Optional


class ComplaintCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)

    description: str = Field(
        min_length=10,
        max_length=3000
    )

    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class ComplaintResponse(BaseModel):
    tracking_id: str
    title: str
    category: Optional[str] = None
    priority: Optional[str] = None
    department: Optional[str] = None
    status: str

    class Config:
        from_attributes = True

