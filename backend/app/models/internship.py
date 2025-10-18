from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Index
from sqlalchemy.sql import func
from app.db.postgres import Base


class Internship(Base):
    """Normalized internship listing model"""
    __tablename__ = "internships"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(50), nullable=False, index=True)
    source_id = Column(String(255), nullable=False, unique=True, index=True)
    title = Column(String(500))
    company = Column(String(255), index=True)
    text = Column(Text, nullable=False)
    location = Column(String(255), index=True)
    posted_at = Column(DateTime(timezone=True))
    skills = Column(JSON, default=list)  # List of extracted skills
    url = Column(String(1000))
    raw_data = Column(JSON)  # Original payload

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Indexes for common queries
    __table_args__ = (
        Index('ix_internships_source_posted_at', 'source', 'posted_at'),
        Index('ix_internships_location_posted_at', 'location', 'posted_at'),
    )

    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "source": self.source,
            "source_id": self.source_id,
            "title": self.title,
            "company": self.company,
            "text": self.text,
            "location": self.location,
            "posted_at": self.posted_at.isoformat() if self.posted_at else None,
            "skills": self.skills or [],
            "url": self.url,
            "raw_data": self.raw_data,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
