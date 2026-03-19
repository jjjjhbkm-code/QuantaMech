from sqlalchemy import (
    Column, String, Float, JSON,
    DateTime, Boolean, Text, Integer
)
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
from datetime import datetime
import uuid


class Analysis(Base):
    """Stores complete pipeline analysis results."""
    __tablename__ = "analyses"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    component_name  = Column(String(100), nullable=False)
    filename        = Column(String(255), nullable=False)
    file_size_mb    = Column(Float)
    applied_load    = Column(Float)
    temperature     = Column(Float)

    # Module results
    cad_result      = Column(JSON)
    surrogate_result= Column(JSON)
    pinn_result     = Column(JSON)
    fmea_result     = Column(JSON)

    # Summary
    overall_risk    = Column(String(50))
    highest_rpn     = Column(Integer)
    safety_factor   = Column(Float)
    max_stress      = Column(Float)
    quality_grade   = Column(String(5))
    shape_type      = Column(String(50))

    # Pipeline info
    steps_completed = Column(Integer)
    total_time_sec  = Column(Float)
    status          = Column(String(50))

    # Timestamps
    created_at      = Column(DateTime, default=datetime.utcnow)
    updated_at      = Column(DateTime, default=datetime.utcnow,
                             onupdate=datetime.utcnow)


class Report(Base):
    """Stores generated PDF reports."""
    __tablename__ = "reports"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    analysis_id     = Column(UUID(as_uuid=True), nullable=False)
    component_name  = Column(String(100))
    pdf_path        = Column(String(500))
    pdf_size_kb     = Column(Float)
    created_at      = Column(DateTime, default=datetime.utcnow)