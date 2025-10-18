import logging
import re
from typing import List, Dict, Any, Set
import spacy
from pathlib import Path

logger = logging.getLogger(__name__)


class NLPProcessor:
    """NLP processor for extracting skills and metadata from internship posts"""

    def __init__(self, spacy_model: str = "en_core_web_sm", skills_file: str = None):
        self.model_name = spacy_model
        self.skills_file = skills_file or str(Path(__file__).parent / "skills_list.txt")

        # Load spaCy model
        try:
            self.nlp = spacy.load(spacy_model)
            logger.info(f"Loaded spaCy model: {spacy_model}")
        except Exception as e:
            logger.error(f"Failed to load spaCy model {spacy_model}: {e}")
            raise

        # Load skills list
        self.skills_set = self._load_skills()
        logger.info(f"Loaded {len(self.skills_set)} skills from {self.skills_file}")

    def _load_skills(self) -> Set[str]:
        """Load skills from text file"""
        skills = set()
        try:
            with open(self.skills_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    # Skip comments and empty lines
                    if line and not line.startswith('#'):
                        skills.add(line.lower())
        except FileNotFoundError:
            logger.warning(f"Skills file not found: {self.skills_file}")
        except Exception as e:
            logger.error(f"Error loading skills file: {e}")

        return skills

    def process_post(self, post: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a single post to extract skills and metadata

        Args:
            post: Post dictionary with 'text' field

        Returns:
            Updated post dictionary with 'skills' field populated
        """
        text = post.get('text', '')
        if not text:
            logger.warning("Empty text in post")
            post['skills'] = []
            return post

        # Extract skills
        skills = self.extract_skills(text)
        post['skills'] = skills

        # Extract additional metadata if not already present
        if not post.get('title'):
            post['title'] = self._extract_title(text)

        if not post.get('company'):
            post['company'] = self._extract_company(text)

        if not post.get('location'):
            post['location'] = self._extract_location(text)

        return post

    def extract_skills(self, text: str) -> List[str]:
        """
        Extract skills from text using rules-based matching + NER fallback

        Args:
            text: Input text

        Returns:
            List of extracted skills
        """
        if not text:
            return []

        text_lower = text.lower()
        found_skills = set()

        # Method 1: Rules-based matching against skills list
        for skill in self.skills_set:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.add(skill)

        # Method 2: spaCy NER for additional entities
        doc = self.nlp(text)

        # Extract PRODUCT, ORG entities that might be technologies
        for ent in doc.ents:
            if ent.label_ in ['PRODUCT', 'ORG']:
                ent_lower = ent.text.lower()
                # Check if it's a known skill
                if ent_lower in self.skills_set:
                    found_skills.add(ent_lower)

        # Method 3: Common patterns
        # Look for "experience with X, Y, and Z"
        patterns = [
            r'experience (?:with|in) ([^.]+)',
            r'knowledge of ([^.]+)',
            r'proficient in ([^.]+)',
            r'familiar with ([^.]+)',
            r'skills?: ([^.]+)',
            r'technologies?: ([^.]+)',
        ]

        for pattern in patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                items = match.group(1)
                # Split by common delimiters
                for item in re.split(r'[,;/&]|\sand\s|\sor\s', items):
                    item = item.strip()
                    if item in self.skills_set:
                        found_skills.add(item)

        return sorted(list(found_skills))

    def _extract_title(self, text: str) -> str:
        """Extract potential job title from text"""
        # Look for common title patterns
        patterns = [
            r'(?:position|role|opportunity|opening):\s*([^\n.]+)',
            r'(?:hiring|seeking|looking for)\s+(?:a\s+)?([^\n.]+?)(?:intern|developer|engineer)',
            r'([^\n.]+?)\s+intern(?:ship)?',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                title = match.group(1).strip()
                # Clean up and return if reasonable length
                if 10 < len(title) < 100:
                    return title

        return None

    def _extract_company(self, text: str) -> str:
        """Extract potential company name from text"""
        doc = self.nlp(text[:500])  # Only process first part

        # Look for ORG entities
        for ent in doc.ents:
            if ent.label_ == 'ORG':
                return ent.text

        return None

    def _extract_location(self, text: str) -> str:
        """Extract location from text"""
        # Zimbabwe-specific locations
        zw_locations = [
            'harare', 'bulawayo', 'chitungwiza', 'mutare', 'gweru',
            'epworth', 'kwekwe', 'kadoma', 'masvingo', 'chinhoyi',
            'norton', 'marondera', 'ruwa', 'zimbabwe'
        ]

        text_lower = text.lower()
        for location in zw_locations:
            if location in text_lower:
                return location.title()

        # Use spaCy NER for other locations
        doc = self.nlp(text[:500])
        for ent in doc.ents:
            if ent.label_ in ['GPE', 'LOC']:
                return ent.text

        return None

    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text for analysis

        Args:
            text: Raw text

        Returns:
            Cleaned text
        """
        # Remove URLs
        text = re.sub(r'http\S+|www\.\S+', '', text)

        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)

        return text.strip()


# Global instance
_nlp_processor = None


def get_nlp_processor(spacy_model: str = None) -> NLPProcessor:
    """Get or create NLPProcessor instance"""
    global _nlp_processor
    if _nlp_processor is None:
        from backend.app.config import settings
        model = spacy_model or settings.SPACY_MODEL
        _nlp_processor = NLPProcessor(spacy_model=model)
    return _nlp_processor


def process_posts(posts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Process multiple posts

    Args:
        posts: List of post dictionaries

    Returns:
        List of processed posts with skills extracted
    """
    processor = get_nlp_processor()
    processed = []

    for post in posts:
        try:
            processed_post = processor.process_post(post)
            processed.append(processed_post)
        except Exception as e:
            logger.error(f"Error processing post: {e}")
            # Add post with empty skills on error
            post['skills'] = []
            processed.append(post)

    return processed


if __name__ == "__main__":
    # Test the processor
    logging.basicConfig(level=logging.INFO)

    test_text = """
    We're hiring a Software Engineering Intern in Harare!

    Requirements:
    - Experience with Python, React, and PostgreSQL
    - Knowledge of Git and Docker
    - Familiarity with REST APIs

    This is a 6-month paid internship at TechZW.
    """

    processor = NLPProcessor()
    skills = processor.extract_skills(test_text)
    print(f"Extracted skills: {skills}")
