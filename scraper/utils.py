import requests
import time
import hashlib
import logging
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser
from typing import Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class ScraperUtils:
    """Utility functions for web scraping"""

    def __init__(self, user_agent: str, timeout: int = 30, max_retries: int = 3, rate_limit_delay: int = 2):
        self.user_agent = user_agent
        self.timeout = timeout
        self.max_retries = max_retries
        self.rate_limit_delay = rate_limit_delay
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.user_agent})
        self._robots_cache: Dict[str, RobotFileParser] = {}
        self._last_request_time: Dict[str, float] = {}

    def check_robots_txt(self, url: str) -> bool:
        """Check if scraping is allowed by robots.txt"""
        try:
            parsed = urlparse(url)
            base_url = f"{parsed.scheme}://{parsed.netloc}"
            robots_url = urljoin(base_url, "/robots.txt")

            if base_url not in self._robots_cache:
                rp = RobotFileParser()
                rp.set_url(robots_url)
                try:
                    rp.read()
                    self._robots_cache[base_url] = rp
                except Exception as e:
                    logger.warning(f"Could not read robots.txt for {base_url}: {e}")
                    # If we can't read robots.txt, assume it's allowed
                    return True

            rp = self._robots_cache[base_url]
            return rp.can_fetch(self.user_agent, url)
        except Exception as e:
            logger.error(f"Error checking robots.txt: {e}")
            return True  # Default to allowing if there's an error

    def rate_limit(self, domain: str):
        """Enforce rate limiting per domain"""
        last_time = self._last_request_time.get(domain, 0)
        elapsed = time.time() - last_time
        if elapsed < self.rate_limit_delay:
            sleep_time = self.rate_limit_delay - elapsed
            logger.debug(f"Rate limiting: sleeping {sleep_time:.2f}s for {domain}")
            time.sleep(sleep_time)
        self._last_request_time[domain] = time.time()

    def fetch_url(self, url: str, method: str = "GET", **kwargs) -> Optional[requests.Response]:
        """Fetch URL with retries and rate limiting"""
        if not self.check_robots_txt(url):
            logger.warning(f"Robots.txt disallows scraping: {url}")
            return None

        parsed = urlparse(url)
        domain = parsed.netloc
        self.rate_limit(domain)

        for attempt in range(self.max_retries):
            try:
                if method.upper() == "GET":
                    response = self.session.get(url, timeout=self.timeout, **kwargs)
                else:
                    response = self.session.request(method, url, timeout=self.timeout, **kwargs)

                response.raise_for_status()
                logger.info(f"Successfully fetched {url}")
                return response

            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1}/{self.max_retries} failed for {url}: {e}")
                if attempt < self.max_retries - 1:
                    backoff = 2 ** attempt
                    time.sleep(backoff)
                else:
                    logger.error(f"All retry attempts failed for {url}")
                    return None

    def generate_source_id(self, source: str, unique_key: str) -> str:
        """Generate a unique source ID"""
        combined = f"{source}:{unique_key}"
        return hashlib.md5(combined.encode()).hexdigest()

    def normalize_post(
        self,
        source: str,
        source_id: str,
        text: str,
        title: Optional[str] = None,
        company: Optional[str] = None,
        location: Optional[str] = None,
        posted_at: Optional[datetime] = None,
        url: Optional[str] = None,
        raw: Optional[Dict[Any, Any]] = None
    ) -> Dict[str, Any]:
        """Normalize scraped post to standard format"""
        return {
            "source": source,
            "source_id": source_id,
            "title": title,
            "company": company,
            "text": text,
            "location": location,
            "posted_at": posted_at.isoformat() if posted_at else None,
            "skills": [],  # To be filled by NLP pipeline
            "url": url,
            "raw": raw or {}
        }

    def deduplicate_by_source_id(self, posts: list, existing_ids: set) -> list:
        """Remove duplicates based on source_id"""
        unique_posts = []
        seen = set(existing_ids)

        for post in posts:
            source_id = post.get("source_id")
            if source_id and source_id not in seen:
                unique_posts.append(post)
                seen.add(source_id)
            else:
                logger.debug(f"Skipping duplicate post: {source_id}")

        logger.info(f"Deduplicated {len(posts)} posts to {len(unique_posts)} unique posts")
        return unique_posts


# Global instance
_scraper_utils = None


def get_scraper_utils(user_agent: str = None, **kwargs) -> ScraperUtils:
    """Get or create ScraperUtils instance"""
    global _scraper_utils
    if _scraper_utils is None:
        from backend.app.config import settings
        ua = user_agent or settings.SCRAPER_USER_AGENT
        _scraper_utils = ScraperUtils(
            user_agent=ua,
            timeout=settings.SCRAPER_REQUEST_TIMEOUT,
            max_retries=settings.SCRAPER_MAX_RETRIES,
            rate_limit_delay=settings.SCRAPER_RATE_LIMIT_DELAY,
            **kwargs
        )
    return _scraper_utils
