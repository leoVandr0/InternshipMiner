import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from scraper.utils import ScraperUtils


class TestScraperUtils:
    """Test suite for scraper utilities"""

    def setup_method(self):
        """Setup test fixtures"""
        self.utils = ScraperUtils(
            user_agent="TestBot/1.0",
            timeout=10,
            max_retries=2,
            rate_limit_delay=0.1
        )

    def test_generate_source_id(self):
        """Test source ID generation"""
        source_id = self.utils.generate_source_id("twitter", "test123")
        assert isinstance(source_id, str)
        assert len(source_id) == 32  # MD5 hash length

        # Same input should produce same output
        source_id2 = self.utils.generate_source_id("twitter", "test123")
        assert source_id == source_id2

        # Different input should produce different output
        source_id3 = self.utils.generate_source_id("twitter", "test456")
        assert source_id != source_id3

    def test_normalize_post(self):
        """Test post normalization"""
        normalized = self.utils.normalize_post(
            source="twitter",
            source_id="test123",
            text="Looking for Python developer intern",
            title="Software Intern",
            company="TechCo",
            location="Harare",
            url="https://example.com"
        )

        assert normalized["source"] == "twitter"
        assert normalized["source_id"] == "test123"
        assert normalized["text"] == "Looking for Python developer intern"
        assert normalized["title"] == "Software Intern"
        assert normalized["company"] == "TechCo"
        assert normalized["location"] == "Harare"
        assert normalized["skills"] == []
        assert normalized["url"] == "https://example.com"

    def test_deduplicate_by_source_id(self):
        """Test deduplication"""
        posts = [
            {"source_id": "1", "text": "Post 1"},
            {"source_id": "2", "text": "Post 2"},
            {"source_id": "1", "text": "Duplicate"},
            {"source_id": "3", "text": "Post 3"},
        ]

        existing_ids = {"2"}
        unique = self.utils.deduplicate_by_source_id(posts, existing_ids)

        assert len(unique) == 2
        assert unique[0]["source_id"] == "1"
        assert unique[1]["source_id"] == "3"

    def test_check_robots_txt(self):
        """Test robots.txt checking"""
        # This should work for most sites
        allowed = self.utils.check_robots_txt("https://example.com/")
        assert isinstance(allowed, bool)


class TestTwitterScraper:
    """Test suite for Twitter scraper"""

    def test_scraper_initialization(self):
        """Test scraper can be initialized"""
        from scraper.twitter import TwitterScraper

        scraper = TwitterScraper(
            search_query="internship zimbabwe",
            max_results=10
        )

        assert scraper.search_query == "internship zimbabwe"
        assert scraper.max_results == 10


class TestIntershalaScraper:
    """Test suite for Internshala scraper"""

    def test_scraper_initialization(self):
        """Test scraper can be initialized"""
        from scraper.internshala import IntershalaScraper

        scraper = IntershalaScraper(
            base_url="https://internshala.com",
            location="zimbabwe"
        )

        assert scraper.base_url == "https://internshala.com"
        assert scraper.location == "zimbabwe"

    def test_build_search_url(self):
        """Test URL building"""
        from scraper.internshala import IntershalaScraper

        scraper = IntershalaScraper(
            base_url="https://internshala.com/internships",
            location="zimbabwe"
        )

        url = scraper._build_search_url()
        assert "zimbabwe" in url.lower()


class TestLinkedInScraper:
    """Test suite for LinkedIn scraper"""

    def test_scraper_initialization(self):
        """Test scraper can be initialized"""
        from scraper.linkedin_fallback import LinkedInFallbackScraper

        scraper = LinkedInFallbackScraper()
        assert scraper.base_url == "https://www.linkedin.com"

    def test_fallback_posts_generation(self):
        """Test fallback posts are generated"""
        from scraper.linkedin_fallback import LinkedInFallbackScraper

        scraper = LinkedInFallbackScraper()
        posts = scraper._generate_fallback_posts()

        assert len(posts) > 0
        assert all("source" in post for post in posts)
        assert all(post["source"] == "linkedin" for post in posts)


class TestUniversityScraper:
    """Test suite for University scraper"""

    def test_scraper_initialization(self):
        """Test scraper can be initialized"""
        from scraper.university_page import UniversityPageScraper

        urls = ["https://example.edu/careers"]
        scraper = UniversityPageScraper(page_urls=urls)

        assert scraper.page_urls == urls


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
