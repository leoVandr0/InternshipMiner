import logging
from typing import List, Dict, Any
from datetime import datetime
import snscrape.modules.twitter as sntwitter
from scraper.utils import get_scraper_utils

logger = logging.getLogger(__name__)


class TwitterScraper:
    """Scraper for Twitter/X using snscrape"""

    def __init__(self, search_query: str, max_results: int = 100):
        self.search_query = search_query
        self.max_results = max_results
        self.utils = get_scraper_utils()

    def scrape(self) -> List[Dict[str, Any]]:
        """
        Scrape Twitter for internship posts

        Returns:
            List of normalized post dictionaries
        """
        logger.info(f"Starting Twitter scrape with query: {self.search_query}")
        posts = []

        try:
            # Use snscrape to search tweets
            scraper = sntwitter.TwitterSearchScraper(self.search_query)

            for i, tweet in enumerate(scraper.get_items()):
                if i >= self.max_results:
                    break

                try:
                    # Generate unique source ID
                    source_id = f"twitter_{tweet.id}"

                    # Extract company mention (basic heuristic)
                    company = self._extract_company(tweet)

                    # Normalize the post
                    normalized = self.utils.normalize_post(
                        source="twitter",
                        source_id=source_id,
                        text=tweet.rawContent,
                        title=None,  # Tweets don't have titles
                        company=company,
                        location=self._extract_location(tweet),
                        posted_at=tweet.date,
                        url=tweet.url,
                        raw={
                            "tweet_id": str(tweet.id),
                            "user": tweet.user.username,
                            "user_display_name": tweet.user.displayname,
                            "likes": tweet.likeCount or 0,
                            "retweets": tweet.retweetCount or 0,
                            "replies": tweet.replyCount or 0,
                            "lang": tweet.lang,
                            "hashtags": tweet.hashtags or []
                        }
                    )

                    posts.append(normalized)
                    logger.debug(f"Scraped tweet {tweet.id}")

                except Exception as e:
                    logger.error(f"Error processing tweet: {e}")
                    continue

            logger.info(f"Successfully scraped {len(posts)} tweets")

        except Exception as e:
            logger.error(f"Twitter scraping failed: {e}")

        return posts

    def _extract_company(self, tweet) -> str:
        """Extract company name from tweet (basic heuristic)"""
        # Look for common patterns like "We're hiring" or "@company"
        text = tweet.rawContent

        # If tweet mentions a user, use that as potential company
        if hasattr(tweet, 'mentionedUsers') and tweet.mentionedUsers:
            return tweet.mentionedUsers[0].username

        # Otherwise, use the posting user's display name
        return tweet.user.displayname if hasattr(tweet.user, 'displayname') else tweet.user.username

    def _extract_location(self, tweet) -> str:
        """Extract location from tweet"""
        # Check if tweet has location data
        if hasattr(tweet, 'place') and tweet.place:
            return tweet.place.fullName

        # Check user location
        if hasattr(tweet.user, 'location') and tweet.user.location:
            return tweet.user.location

        # Default to Zimbabwe if query contains it
        if 'zimbabwe' in self.search_query.lower() or 'harare' in self.search_query.lower():
            return "Zimbabwe"

        return None


def scrape_twitter(search_query: str = None, max_results: int = None) -> List[Dict[str, Any]]:
    """
    Convenience function to scrape Twitter

    Args:
        search_query: Twitter search query (defaults to config)
        max_results: Maximum number of results (defaults to config)

    Returns:
        List of normalized posts
    """
    from backend.app.config import settings

    query = search_query or settings.TWITTER_SEARCH_QUERY
    max_res = max_results or settings.TWITTER_MAX_RESULTS

    scraper = TwitterScraper(search_query=query, max_results=max_res)
    return scraper.scrape()


if __name__ == "__main__":
    # Test the scraper
    logging.basicConfig(level=logging.INFO)
    posts = scrape_twitter()
    print(f"Scraped {len(posts)} posts")
    if posts:
        print("\nSample post:")
        import json
        print(json.dumps(posts[0], indent=2, default=str))
