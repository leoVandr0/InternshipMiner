import sys
import logging
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.celery_app import celery_app
from app.db.mongo import get_mongo_db
from app.db.postgres import SessionLocal
from app.models.internship import Internship
from scraper.twitter import scrape_twitter
from scraper.internshala import scrape_internshala
from scraper.linkedin_fallback import scrape_linkedin
from scraper.university_page import scrape_university_pages
from nlp.processor import process_posts
from datetime import datetime
from dateutil import parser as date_parser

logger = logging.getLogger(__name__)


def save_posts_to_db(posts: list):
    """
    Save posts to both MongoDB (raw) and PostgreSQL (normalized)

    Args:
        posts: List of normalized post dictionaries
    """
    if not posts:
        logger.info("No posts to save")
        return

    # Get database connections
    mongo_db = get_mongo_db()
    postgres_db = SessionLocal()

    try:
        # Process posts with NLP
        processed_posts = process_posts(posts)

        saved_count = 0
        skipped_count = 0

        for post in processed_posts:
            try:
                # Check if already exists in PostgreSQL
                existing = postgres_db.query(Internship).filter(
                    Internship.source_id == post['source_id']
                ).first()

                if existing:
                    logger.debug(f"Post already exists: {post['source_id']}")
                    skipped_count += 1
                    continue

                # Save raw post to MongoDB
                mongo_db.raw_posts.insert_one({
                    **post,
                    'scraped_at': datetime.utcnow()
                })

                # Parse posted_at if it's a string
                posted_at = post.get('posted_at')
                if isinstance(posted_at, str):
                    try:
                        posted_at = date_parser.parse(posted_at)
                    except Exception:
                        posted_at = None

                # Save normalized post to PostgreSQL
                internship = Internship(
                    source=post['source'],
                    source_id=post['source_id'],
                    title=post.get('title'),
                    company=post.get('company'),
                    text=post['text'],
                    location=post.get('location'),
                    posted_at=posted_at,
                    skills=post.get('skills', []),
                    url=post.get('url'),
                    raw_data=post.get('raw', {})
                )

                postgres_db.add(internship)
                postgres_db.commit()

                saved_count += 1
                logger.info(f"Saved post: {post['source_id']}")

            except Exception as e:
                logger.error(f"Error saving post {post.get('source_id')}: {e}")
                postgres_db.rollback()
                continue

        logger.info(f"Saved {saved_count} new posts, skipped {skipped_count} duplicates")

    except Exception as e:
        logger.error(f"Error in save_posts_to_db: {e}")
        raise
    finally:
        postgres_db.close()


@celery_app.task(name='app.tasks.scrape_twitter_task')
def scrape_twitter_task():
    """Celery task to scrape Twitter"""
    logger.info("Starting Twitter scraping task")
    try:
        posts = scrape_twitter()
        save_posts_to_db(posts)
        logger.info(f"Twitter scraping task completed: {len(posts)} posts")
        return {"status": "success", "count": len(posts)}
    except Exception as e:
        logger.error(f"Twitter scraping task failed: {e}")
        return {"status": "error", "message": str(e)}


@celery_app.task(name='app.tasks.scrape_internshala_task')
def scrape_internshala_task():
    """Celery task to scrape Internshala"""
    logger.info("Starting Internshala scraping task")
    try:
        posts = scrape_internshala()
        save_posts_to_db(posts)
        logger.info(f"Internshala scraping task completed: {len(posts)} posts")
        return {"status": "success", "count": len(posts)}
    except Exception as e:
        logger.error(f"Internshala scraping task failed: {e}")
        return {"status": "error", "message": str(e)}


@celery_app.task(name='app.tasks.scrape_linkedin_task')
def scrape_linkedin_task():
    """Celery task to scrape LinkedIn"""
    logger.info("Starting LinkedIn scraping task")
    try:
        posts = scrape_linkedin()
        save_posts_to_db(posts)
        logger.info(f"LinkedIn scraping task completed: {len(posts)} posts")
        return {"status": "success", "count": len(posts)}
    except Exception as e:
        logger.error(f"LinkedIn scraping task failed: {e}")
        return {"status": "error", "message": str(e)}


@celery_app.task(name='app.tasks.scrape_university_task')
def scrape_university_task():
    """Celery task to scrape university pages"""
    logger.info("Starting university scraping task")
    try:
        posts = scrape_university_pages()
        save_posts_to_db(posts)
        logger.info(f"University scraping task completed: {len(posts)} posts")
        return {"status": "success", "count": len(posts)}
    except Exception as e:
        logger.error(f"University scraping task failed: {e}")
        return {"status": "error", "message": str(e)}


@celery_app.task(name='app.tasks.scrape_all_sources')
def scrape_all_sources():
    """Scrape all sources at once"""
    logger.info("Starting scraping task for all sources")
    results = {}

    # Twitter
    try:
        posts = scrape_twitter()
        save_posts_to_db(posts)
        results['twitter'] = {"status": "success", "count": len(posts)}
    except Exception as e:
        logger.error(f"Twitter scraping failed: {e}")
        results['twitter'] = {"status": "error", "message": str(e)}

    # Internshala
    try:
        posts = scrape_internshala()
        save_posts_to_db(posts)
        results['internshala'] = {"status": "success", "count": len(posts)}
    except Exception as e:
        logger.error(f"Internshala scraping failed: {e}")
        results['internshala'] = {"status": "error", "message": str(e)}

    # LinkedIn
    try:
        posts = scrape_linkedin()
        save_posts_to_db(posts)
        results['linkedin'] = {"status": "success", "count": len(posts)}
    except Exception as e:
        logger.error(f"LinkedIn scraping failed: {e}")
        results['linkedin'] = {"status": "error", "message": str(e)}

    # University
    try:
        posts = scrape_university_pages()
        save_posts_to_db(posts)
        results['university'] = {"status": "success", "count": len(posts)}
    except Exception as e:
        logger.error(f"University scraping failed: {e}")
        results['university'] = {"status": "error", "message": str(e)}

    logger.info("Completed scraping all sources")
    return results
