from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.database import Base

class Interaction(Base):
    """
    SQLAlchemy model representing an HCP interaction log.
    """
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True, nullable=False)
    
    # Form fields
    hcp_name = Column(String, nullable=True)
    date = Column(String, nullable=True) # ISO format string
    product = Column(String, nullable=True)
    sentiment = Column(String, nullable=True)
    brochures_shared = Column(Boolean, nullable=True, default=False)
    transcript = Column(String, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
