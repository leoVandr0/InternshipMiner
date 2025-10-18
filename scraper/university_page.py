import logging
from typing import List, Dict, Any
from datetime import datetime
from bs4 import BeautifulSoup
from scraper.utils import get_scraper_utils

logger = logging.getLogger(__name__)


class UniversityPageScraper:
    """Scraper for university career pages"""

    def __init__(self, page_urls: List[str]):
        self.page_urls = page_urls
        self.utils = get_scraper_utils()

    def scrape(self) -> List[Dict[str, Any]]:
        """
        Scrape university career pages for internship opportunities

        Returns:
            List of normalized post dictionaries
        """
        logger.info(f"Starting university page scrape for {len(self.page_urls)} URLs")
        all_posts = []

        for url in self.page_urls:
            try:
                posts = self._scrape_page(url)
                all_posts.extend(posts)
            except Exception as e:
                logger.error(f"Error scraping {url}: {e}")
                continue

        logger.info(f"Successfully scraped {len(all_posts)} posts from university pages")
        return all_posts

    def _scrape_page(self, url: str) -> List[Dict[str, Any]]:
        """Scrape a single university page"""
        logger.info(f"Scraping university page: {url}")
        posts = []

        # Fetch the page
        response = self.utils.fetch_url(url)
        if not response:
            logger.warning(f"Failed to fetch page: {url}")
            return posts

        soup = BeautifulSoup(response.content, 'html.parser')

        # Extract university name from URL or page
        university = self._extract_university_name(url, soup)

        # Find job/internship listings
        # Try multiple strategies since university pages vary
        listings = self._find_listings(soup)

        logger.info(f"Found {len(listings)} potential listings on {url}")

        for listing in listings:
            try:
                post = self._parse_listing(listing, url, university)
                if post:
                    posts.append(post)
            except Exception as e:
                logger.error(f"Error parsing listing: {e}")
                continue

        return posts

    def _extract_university_name(self, url: str, soup: BeautifulSoup) -> str:
        """Extract university name from URL or page"""
        # Try to get from URL
        if 'uz.ac.zw' in url:
            return "University of Zimbabwe"
        elif 'nust.ac.zw' in url:
            return "National University of Science and Technology"
        elif 'msu.ac.zw' in url:
            return "Midlands State University"

        # Try to get from page title
        title = soup.find('title')
        if title:
            return title.get_text(strip=True).split('-')[0].strip()

        return "University (Zimbabwe)"

    def _find_listings(self, soup: BeautifulSoup) -> List:
        """Find job/internship listings on the page"""
        listings = []

        # Strategy 1: Look for common job listing classes
        listings.extend(soup.find_all(['div', 'article', 'li'], class_=lambda x: x and any(
            k in str(x).lower() for k in ['job', 'career', 'internship', 'opportunity', 'vacancy']
        )))

        # Strategy 2: Look for list items in career sections
        career_sections = soup.find_all(['div', 'section'], class_=lambda x: x and 'career' in str(x).lower())
        for section in career_sections:
            listings.extend(section.find_all(['li', 'div', 'article']))

        # Strategy 3: Look for tables with job listings
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')[1:]  # Skip header row
            listings.extend(rows)

        # Strategy 4: If nothing found, look for main content area
        if not listings:
            main_content = soup.find(['main', 'article', 'div'], class_=lambda x: x and 'content' in str(x).lower())
            if main_content:
                listings = main_content.find_all(['div', 'p'], recursive=False)

        return listings[:20]  # Limit to first 20 listings

    def _parse_listing(self, listing, page_url: str, university: str) -> Dict[str, Any]:
        """Parse individual listing"""
        # Extract title
        title_elem = listing.find(['h2', 'h3', 'h4', 'strong', 'b'])
        title = title_elem.get_text(strip=True) if title_elem else None

        # Extract text content
        text = listing.get_text(strip=True)

        # Filter out non-internship listings
        text_lower = text.lower()
        if not any(keyword in text_lower for keyword in ['intern', 'trainee', 'student', 'graduate']):
            return None

        # Skip if listing is too short (likely not a real listing)
        if len(text) < 50:
            return None

        # Extract URL if listing has a link
        link = listing.find('a', href=True)
        url = link['href'] if link else page_url
        if url and not url.startswith('http'):
            # Make relative URL absolute
            from urllib.parse import urljoin
            url = urljoin(page_url, url)

        # Generate source ID
        unique_key = f"{page_url}_{text[:50]}"
        source_id = self.utils.generate_source_id("university", unique_key)

        # Normalize
        return self.utils.normalize_post(
            source="university",
            source_id=source_id,
            text=text,
            title=title,
            company=university,
            location="Zimbabwe",
            posted_at=datetime.now(),  # Most university pages don't show dates
            url=url,
            raw={
                "page_url": page_url,
                "university": university
            }
        )


def scrape_university_pages(page_urls: List[str] = None) -> List[Dict[str, Any]]:
    """
    Convenience function to scrape university pages

    Args:
        page_urls: List of university page URLs (defaults to config)

    Returns:
        List of normalized posts
    """
    from backend.app.config import settings

    urls = page_urls or settings.university_pages_list

    if not urls:
        logger.warning("No university page URLs configured")
        return []

    scraper = UniversityPageScraper(page_urls=urls)
    return scraper.scrape()


if __name__ == "__main__":
    # Test the scraper
    logging.basicConfig(level=logging.INFO)
    posts = scrape_university_pages()
    print(f"Scraped {len(posts)} posts")
    if posts:
        print("\nSample post:")
        import json
        print(json.dumps(posts[0], indent=2, default=str))
