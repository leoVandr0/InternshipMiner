import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from nlp.processor import NLPProcessor


class TestNLPProcessor:
    """Test suite for NLP processor"""

    def setup_method(self):
        """Setup test fixtures"""
        self.processor = NLPProcessor()

    def test_processor_initialization(self):
        """Test processor can be initialized"""
        assert self.processor.nlp is not None
        assert len(self.processor.skills_set) > 0

    def test_extract_skills_basic(self):
        """Test basic skills extraction"""
        text = "We need a developer with Python, JavaScript, and React experience."
        skills = self.processor.extract_skills(text)

        assert "python" in skills
        assert "javascript" in skills
        assert "react" in skills

    def test_extract_skills_case_insensitive(self):
        """Test case insensitive extraction"""
        text = "Experience with PYTHON, JavaScript, and ReAcT required."
        skills = self.processor.extract_skills(text)

        assert "python" in skills
        assert "javascript" in skills
        assert "react" in skills

    def test_extract_skills_with_context(self):
        """Test extraction from contextual sentences"""
        text = """
        We're looking for an intern with knowledge of:
        - Python and Django
        - PostgreSQL and MongoDB
        - Docker and Git
        """
        skills = self.processor.extract_skills(text)

        assert "python" in skills
        assert "django" in skills
        assert "postgresql" in skills
        assert "mongodb" in skills
        assert "docker" in skills
        assert "git" in skills

    def test_extract_skills_empty_text(self):
        """Test extraction from empty text"""
        skills = self.processor.extract_skills("")
        assert skills == []

    def test_extract_skills_no_matches(self):
        """Test extraction when no skills match"""
        text = "This is just some random text without any technical terms."
        skills = self.processor.extract_skills(text)
        # Might find some partial matches, but should be minimal
        assert len(skills) < 3

    def test_process_post(self):
        """Test processing a complete post"""
        post = {
            "source": "twitter",
            "source_id": "test123",
            "text": "Software Engineering Intern needed in Harare! Must know Python, React, and PostgreSQL.",
            "title": None,
            "company": None,
            "location": None,
        }

        processed = self.processor.process_post(post)

        assert "skills" in processed
        assert "python" in processed["skills"]
        assert "react" in processed["skills"]
        assert "postgresql" in processed["skills"]

    def test_preprocess_text(self):
        """Test text preprocessing"""
        text = """
        Check out https://example.com for more info!
        Email us at test@example.com
        Multiple    spaces   here
        """

        processed = self.processor.preprocess_text(text)

        assert "https://example.com" not in processed
        assert "test@example.com" not in processed
        assert "  " not in processed  # No double spaces

    def test_extract_location_zimbabwe(self):
        """Test location extraction for Zimbabwe"""
        text = "Internship opportunity in Harare, Zimbabwe"
        location = self.processor._extract_location(text)

        assert location is not None
        assert "harare" in location.lower() or "zimbabwe" in location.lower()

    def test_skills_deduplication(self):
        """Test that skills are deduplicated"""
        text = "Python Python Python React React JavaScript"
        skills = self.processor.extract_skills(text)

        # Each skill should appear only once
        assert skills.count("python") == 1
        assert skills.count("react") == 1
        assert skills.count("javascript") == 1


class TestNLPIntegration:
    """Integration tests for NLP pipeline"""

    def test_process_sample_posts(self):
        """Test processing sample posts from data file"""
        import json
        from nlp.processor import process_posts

        # Load sample posts
        sample_file = Path(__file__).parent.parent.parent / "data" / "sample_posts.json"

        if sample_file.exists():
            with open(sample_file) as f:
                posts = json.load(f)

            processed = process_posts(posts)

            assert len(processed) == len(posts)
            assert all("skills" in post for post in processed)

            # At least some posts should have skills extracted
            total_skills = sum(len(post["skills"]) for post in processed)
            assert total_skills > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
