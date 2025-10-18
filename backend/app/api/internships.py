from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.db.postgres import get_db
from app.models.internship import Internship
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/internships", tags=["internships"])


@router.get("/")
def get_internships(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    source: Optional[str] = None,
    location: Optional[str] = None,
    skill: Optional[str] = None,
    company: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get list of internships with optional filters

    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        source: Filter by source (twitter, internshala, linkedin, university)
        location: Filter by location
        skill: Filter by skill
        company: Filter by company name
        search: Full-text search in title and text
    """
    query = db.query(Internship)

    # Apply filters
    if source:
        query = query.filter(Internship.source == source)

    if location:
        query = query.filter(Internship.location.ilike(f"%{location}%"))

    if company:
        query = query.filter(Internship.company.ilike(f"%{company}%"))

    if skill:
        # PostgreSQL JSON array contains
        query = query.filter(Internship.skills.contains([skill.lower()]))

    if search:
        # Search in title and text
        search_filter = f"%{search}%"
        query = query.filter(
            (Internship.title.ilike(search_filter)) |
            (Internship.text.ilike(search_filter))
        )

    # Order by posted_at descending, then by created_at
    query = query.order_by(desc(Internship.posted_at), desc(Internship.created_at))

    # Get total count
    total = query.count()

    # Apply pagination
    internships = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": [internship.to_dict() for internship in internships]
    }


@router.get("/{internship_id}")
def get_internship(internship_id: int, db: Session = Depends(get_db)):
    """Get a specific internship by ID"""
    internship = db.query(Internship).filter(Internship.id == internship_id).first()

    if not internship:
        return {"error": "Internship not found"}, 404

    return internship.to_dict()


@router.get("/stats/summary")
def get_stats_summary(db: Session = Depends(get_db)):
    """Get summary statistics"""
    total_internships = db.query(func.count(Internship.id)).scalar()

    # Count by source
    by_source = db.query(
        Internship.source,
        func.count(Internship.id).label('count')
    ).group_by(Internship.source).all()

    # Count by location (top 10)
    by_location = db.query(
        Internship.location,
        func.count(Internship.id).label('count')
    ).filter(
        Internship.location.isnot(None)
    ).group_by(
        Internship.location
    ).order_by(
        desc('count')
    ).limit(10).all()

    # Top companies
    by_company = db.query(
        Internship.company,
        func.count(Internship.id).label('count')
    ).filter(
        Internship.company.isnot(None)
    ).group_by(
        Internship.company
    ).order_by(
        desc('count')
    ).limit(10).all()

    return {
        "total_internships": total_internships,
        "by_source": [{"source": s, "count": c} for s, c in by_source],
        "by_location": [{"location": l, "count": c} for l, c in by_location],
        "by_company": [{"company": co, "count": c} for co, c in by_company],
    }


@router.get("/stats/skills")
def get_skills_stats(limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    """Get top skills statistics"""
    # This requires PostgreSQL with JSONB support
    # Get all internships with skills
    internships = db.query(Internship.skills).filter(
        Internship.skills.isnot(None)
    ).all()

    # Count skills manually
    skill_counts = {}
    for (skills,) in internships:
        if skills:
            for skill in skills:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1

    # Sort by count and get top N
    top_skills = sorted(skill_counts.items(), key=lambda x: x[1], reverse=True)[:limit]

    return {
        "total_unique_skills": len(skill_counts),
        "top_skills": [{"skill": skill, "count": count} for skill, count in top_skills]
    }
