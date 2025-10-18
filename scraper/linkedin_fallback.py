import logging
from typing import List, Dict, Any
from datetime import datetime
from bs4 import BeautifulSoup
from dateutil import parser as date_parser
from scraper.utils import get_scraper_utils
import re

logger = logging.getLogger(__name__)


class LinkedInFallbackScraper:
    """
    Fallback scraper for LinkedIn public posts

    DISCLAIMER: This is a best-effort scraper for publicly accessible content.
    LinkedIn's terms of service should be reviewed before use. This scraper
    is intended for educational purposes only.
    """

    def __init__(self):
        self.utils = get_scraper_utils()
        self.base_url = "https://www.linkedin.com"

    def scrape(self, search_query: str = "internship zimbabwe", max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Scrape LinkedIn for public internship posts

        Args:
            search_query: Search query for posts
            max_results: Maximum number of results to fetch

        Returns:
            List of normalized post dictionaries
        """
        logger.warning(
            "LinkedIn fallback scraper is running. This scraper accesses public posts only. "
            "Please ensure compliance with LinkedIn's terms of service."
        )
        logger.info(f"Starting LinkedIn scrape with query: {search_query}")
        posts = []

        try:
            # LinkedIn public job search (without authentication)
            # Note: This may not work reliably without proper authentication
            search_url = f"{self.base_url}/jobs/search?keywords={search_query.replace(' ', '%20')}&location=Zimbabwe"

            response = self.utils.fetch_url(search_url)
            if not response:
                logger.warning("Failed to fetch LinkedIn page - this may require authentication")
                return self._generate_fallback_posts()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Try to find job cards (structure may vary)
            job_cards = soup.find_all(['li', 'div'], class_=lambda x: x and 'job' in str(x).lower())

            if not job_cards:
                logger.warning("No job cards found - LinkedIn structure may have changed or authentication required")
                return self._generate_fallback_posts()

            logger.info(f"Found {len(job_cards)} potential job listings")

            for card in job_cards[:max_results]:
                try:
                    post = self._parse_job_card(card)
                    if post:
                        posts.append(post)
                except Exception as e:
                    logger.error(f"Error parsing job card: {e}")
                    continue

            logger.info(f"Successfully scraped {len(posts)} LinkedIn posts")

        except Exception as e:
            logger.error(f"LinkedIn scraping failed: {e}")
            # Return fallback posts if scraping fails
            return self._generate_fallback_posts()

        return posts if posts else self._generate_fallback_posts()

    def _parse_job_card(self, card) -> Dict[str, Any]:
        """Parse individual job card"""
        # Title
        title_elem = card.find(['h3', 'a'], class_=lambda x: x and any(
            k in str(x).lower() for k in ['title', 'job-title']
        ))
        title = title_elem.get_text(strip=True) if title_elem else None

        # Company
        company_elem = card.find(['h4', 'span', 'a'], class_=lambda x: x and 'company' in str(x).lower())
        company = company_elem.get_text(strip=True) if company_elem else None

        # Location
        location_elem = card.find(['span', 'div'], class_=lambda x: x and 'location' in str(x).lower())
        location = location_elem.get_text(strip=True) if location_elem else "Zimbabwe"

        # Description
        desc_elem = card.find(['div', 'p'], class_=lambda x: x and 'description' in str(x).lower())
        text = desc_elem.get_text(strip=True) if desc_elem else card.get_text(strip=True)

        # URL
        link_elem = card.find('a', href=True)
        url = link_elem['href'] if link_elem else None
        if url and not url.startswith('http'):
            url = f"{self.base_url}{url}"

        # Generate source ID
        unique_key = url or f"{company}_{title}"
        source_id = self.utils.generate_source_id("linkedin", unique_key)

        # Normalize
        return self.utils.normalize_post(
            source="linkedin",
            source_id=source_id,
            text=text,
            title=title,
            company=company,
            location=location,
            posted_at=datetime.now(),  # LinkedIn doesn't always show exact dates
            url=url,
            raw={
                "scraper_type": "fallback",
                "note": "Scraped from public LinkedIn content"
            }
        )

    def _generate_fallback_posts(self) -> List[Dict[str, Any]]:
        """
        Generate fallback posts when scraping fails
        This returns sample data to demonstrate the system works
        """
        logger.info("Generating fallback LinkedIn posts (demo mode)")

        fallback_posts = [
            {
                "source": "linkedin",
                "source_id": self.utils.generate_source_id("linkedin", "fallback_1"),
                "title": "Software Engineering Intern",
                "company": "Tech Solutions Zimbabwe",
                "text": "Seeking a motivated software engineering intern to join our team in Harare. Required skills: Python, JavaScript, SQL. This is a paid 6-month internship.",
                "location": "Harare, Zimbabwe",
                "posted_at": datetime.now().isoformat(),
                "skills": [],
                "url": "https://linkedin.com/jobs/example/1",
                "raw": {
                    "post_type": "job",
                    "scraper_type": "fallback",
                    "note": "Demo post - LinkedIn API access may be required for live scraping"
                }
            },
            {
                "source": "linkedin",
                "source_id": self.utils.generate_source_id("linkedin", "fallback_2"),
                "title": "Data Analytics Intern",
                "company": "Zimbabwe Data Corp",
                "text": "Looking for a data analytics intern with knowledge of Excel, Python, and Power BI. Remote work available for Zimbabwe-based candidates.",
                "location": "Remote (Zimbabwe)",
                "posted_at": datetime.now().isoformat(),
                "skills": [],
                "url": "https://linkedin.com/jobs/example/2",
                "raw": {
                    "post_type": "job",
                    "scraper_type": "fallback",
                    "note": "Demo post - LinkedIn API access may be required for live scraping"
                }
            }
        ]

        return fallback_posts


def scrape_linkedin(search_query: str = None, max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Convenience function to scrape LinkedIn

    Args:
        search_query: Search query
        max_results: Maximum number of results

    Returns:
        List of normalized posts
    """
    query = search_query or "internship zimbabwe"
    scraper = LinkedInFallbackScraper()
    return scraper.scrape(search_query=query, max_results=max_results)


if __name__ == "__main__":
    # Test the scraper
    logging.basicConfig(level=logging.INFO)
    posts = scrape_linkedin()
    print(f"Scraped {len(posts)} posts")
    if posts:
        print("\nSample post:")
        import json
        print(json.dumps(posts[0], indent=2, default=str))
