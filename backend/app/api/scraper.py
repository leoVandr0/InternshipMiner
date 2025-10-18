from fastapi import APIRouter, BackgroundTasks
from app.tasks import (
    scrape_twitter_task,
    scrape_internshala_task,
    scrape_linkedin_task,
    scrape_university_task,
    scrape_all_sources
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/scraper", tags=["scraper"])


@router.post("/trigger/{source}")
def trigger_scraper(source: str, background_tasks: BackgroundTasks):
    """
    Trigger scraping for a specific source

    Args:
        source: Source to scrape (twitter, internshala, linkedin, university, all)
    """
    source = source.lower()

    if source == "twitter":
        task = scrape_twitter_task.delay()
        return {
            "status": "started",
            "source": source,
            "task_id": task.id,
            "message": "Twitter scraping task started"
        }

    elif source == "internshala":
        task = scrape_internshala_task.delay()
        return {
            "status": "started",
            "source": source,
            "task_id": task.id,
            "message": "Internshala scraping task started"
        }

    elif source == "linkedin":
        task = scrape_linkedin_task.delay()
        return {
            "status": "started",
            "source": source,
            "task_id": task.id,
            "message": "LinkedIn scraping task started"
        }

    elif source == "university":
        task = scrape_university_task.delay()
        return {
            "status": "started",
            "source": source,
            "task_id": task.id,
            "message": "University scraping task started"
        }

    elif source == "all":
        task = scrape_all_sources.delay()
        return {
            "status": "started",
            "source": source,
            "task_id": task.id,
            "message": "Scraping all sources task started"
        }

    else:
        return {
            "status": "error",
            "message": f"Unknown source: {source}. Valid sources: twitter, internshala, linkedin, university, all"
        }, 400


@router.get("/status/{task_id}")
def get_task_status(task_id: str):
    """Get status of a scraping task"""
    from celery.result import AsyncResult

    task = AsyncResult(task_id)

    return {
        "task_id": task_id,
        "status": task.status,
        "result": task.result if task.ready() else None,
    }
