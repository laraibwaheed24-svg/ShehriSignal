
from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Text,
    Float,
    DateTime,
    ForeignKey,
    func
)

from backend.database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(BigInteger, primary_key=True, index=True)
    tracking_id = Column(String(30), unique=True, nullable=False)

    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)

    category = Column(String(100))
    priority = Column(String(20))
    department = Column(String(100))
    ai_summary = Column(Text)

    location = Column(String(255))
    latitude = Column(Float)
    longitude = Column(Float)

    image_url = Column(Text)

    status = Column(
        String(30),
        default="Reported",
        server_default="Reported"
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )


class ComplaintStatusHistory(Base):
    __tablename__ = "complaint_status_history"

    id = Column(BigInteger, primary_key=True, index=True)

    complaint_id = Column(
        BigInteger,
        ForeignKey("complaints.id", ondelete="CASCADE"),
        nullable=False
    )

    old_status = Column(String(30))
    new_status = Column(String(30), nullable=False)

    updated_by = Column(String(100))
    remarks = Column(Text)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

