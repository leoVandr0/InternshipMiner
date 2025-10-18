import logging
from typing import List, Dict, Any
from datetime import datetime
from bs4 import BeautifulSoup
from dateutil import parser as date_parser
from scraper.utils import get_scraper_utils

logger = logging.getLogger(__name__)


class IntershalaScraper:
    """Scraper for Internshala (example job board)"""

    def __init__(self, base_url: str, location: str = ""):
        self.base_url = base_url
        self.location = location
        self.utils = get_scraper_utils()

    def scrape(self) -> List[Dict[str, Any]]:
        """
        Scrape Internshala for internship listings

        Returns:
            List of normalized post dictionaries
        """
        logger.info(f"Starting Internshala scrape for location: {self.location}")
        posts = []

        try:
            # Construct search URL
            search_url = self._build_search_url()

            # Fetch the page
            response = self.utils.fetch_url(search_url)
            if not response:
                logger.error("Failed to fetch Internshala page")
                return posts

            soup = BeautifulSoup(response.content, 'html.parser')

            # Find internship listings (this is a generic structure)
            # Note: Actual Internshala structure may differ
            listings = soup.find_all('div', class_=['internship_meta', 'individual_internship'])

            if not listings:
                # Fallback: try alternative selectors
                listings = soup.find_all(['article', 'div'], class_=lambda x: x and 'internship' in x.lower())

            logger.info(f"Found {len(listings)} potential listings")

            for listing in listings:
                try:
                    post = self._parse_listing(listing)
                    if post:
                        posts.append(post)
                except Exception as e:
                    logger.error(f"Error parsing listing: {e}")
                    continue

            logger.info(f"Successfully scraped {len(posts)} Internshala listings")

        except Exception as e:
            logger.error(f"Internshala scraping failed: {e}")

        return posts

    def _build_search_url(self) -> str:
        """Build search URL with parameters"""
        url = self.base_url
        if self.location:
            # Add location parameter (adjust based on actual API)
            url = f"{url}?location={self.location}"
        return url

    def _parse_listing(self, listing) -> Dict[str, Any]:
        """Parse individual internship listing"""
        # Title
        title_elem = listing.find(['h3', 'h4', 'a'], class_=lambda x: x and any(
            k in str(x).lower() for k in ['title', 'heading', 'profile']
        ))
        title = title_elem.get_text(strip=True) if title_elem else None

        # Company
        company_elem = listing.find(['div', 'span', 'a'], class_=lambda x: x and 'company' in str(x).lower())
        company = company_elem.get_text(strip=True) if company_elem else None

        # Location
        location_elem = listing.find(['div', 'span'], class_=lambda x: x and 'location' in str(x).lower())
        location = location_elem.get_text(strip=True) if location_elem else self.location or "Zimbabwe"

        # Description/text
        desc_elem = listing.find(['div', 'p'], class_=lambda x: x and any(
            k in str(x).lower() for k in ['description', 'detail', 'content']
        ))
        text = desc_elem.get_text(strip=True) if desc_elem else ""

        # If no description found, use all text from listing
        if not text:
            text = listing.get_text(strip=True)

        # URL
        link_elem = listing.find('a', href=True)
        url = link_elem['href'] if link_elem else None
        if url and not url.startswith('http'):
            url = f"{self.base_url.rstrip('/')}/{url.lstrip('/')}"

        # Posted date
        date_elem = listing.find(['span', 'div'], class_=lambda x: x and any(
            k in str(x).lower() for k in ['date', 'posted', 'time']
        ))
        posted_at = self._parse_date(date_elem.get_text(strip=True)) if date_elem else None

        # Generate source ID from URL or title
        unique_key = url or f"{company}_{title}_{location}"
        source_id = self.utils.generate_source_id("internshala", unique_key)

        # Extract additional metadata
        raw = {
            "html_classes": listing.get('class', []),
        }

        # Look for stipend/duration
        stipend_elem = listing.find(text=lambda t: t and 'stipend' in t.lower())
        if stipend_elem:
            raw['stipend'] = stipend_elem.strip()

        duration_elem = listing.find(text=lambda t: t and any(k in t.lower() for k in ['month', 'duration', 'weeks']))
        if duration_elem:
            raw['duration'] = duration_elem.strip()

        # Normalize
        return self.utils.normalize_post(
            source="internshala",
            source_id=source_id,
            text=text,
            title=title,
            company=company,
            location=location,
            posted_at=posted_at,
            url=url,
            raw=raw
        )

    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime"""
        try:
            return date_parser.parse(date_str, fuzzy=True)
        except Exception:
            return None


def scrape_internshala(base_url: str = None, location: str = None) -> List[Dict[str, Any]]:
    """
    Convenience function to scrape Internshala

    Args:
        base_url: Base URL for Internshala (defaults to config)
        location: Location filter (defaults to config)

    Returns:
        List of normalized posts
    """
    from backend.app.config import settings

    url = base_url or settings.INTERNSHALA_BASE_URL
    loc = location or settings.INTERNSHALA_LOCATION

    scraper = IntershalaScraper(base_url=url, location=loc)
    return scraper.scrape()


if __name__ == "__main__":
    # Test the scraper
    logging.basicConfig(level=logging.INFO)
    posts = scrape_internshala()
    print(f"Scraped {len(posts)} posts")
    if posts:
        print("\nSample post:")
        import json
        print(json.dumps(posts[0], indent=2, default=str))
