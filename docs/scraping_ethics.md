# Scraping Ethics and Compliance

## Overview

InternshipMiner is designed to collect publicly available internship data from various sources. This document outlines our ethical approach to web scraping and data collection.

## Principles

### 1. Public Data Only

We only collect data that is:
- Publicly accessible without authentication
- Not behind paywalls or access restrictions
- Intended for public consumption

### 2. Robots.txt Compliance

- All scrapers check and respect `robots.txt` files
- If a site's `robots.txt` disallows scraping, we skip it
- Implementation in `scraper/utils.py:check_robots_txt()`

### 3. Rate Limiting

- Configurable delays between requests (default: 2 seconds)
- Exponential backoff on errors
- Maximum retry limits
- No parallel requests to the same domain

### 4. Respectful Scraping

- User-Agent header identifies us: `InternshipMiner/1.0 (Educational Research Project)`
- Request timeouts to avoid hanging connections
- Graceful error handling
- No aggressive or abusive patterns

## Source-Specific Notes

### Twitter/X (via snscrape)

- **Tool**: snscrape - accesses public tweets without authentication
- **Data**: Only public tweets containing internship-related keywords
- **Compliance**: Twitter's public data is accessible; snscrape doesn't violate ToS for public content
- **Limitations**: Rate-limited to avoid overload

### Internshala

- **Approach**: BeautifulSoup scraping of public listings
- **Compliance**: Respects robots.txt
- **Note**: This is an example implementation; actual deployment should verify compliance with Internshala's ToS

### LinkedIn

- **Approach**: Fallback scraper with disclaimers
- **Compliance**: Only attempts to access public job posts
- **Important**: LinkedIn's ToS should be reviewed before production use
- **Fallback**: Demo data returned when scraping fails/is restricted

### University Career Pages

- **Approach**: HTML parsing of public career pages
- **Compliance**: Public institutional pages intended for broad access
- **Verification**: robots.txt check before scraping

## Technical Implementation

### Rate Limiting (scraper/utils.py)

```python
def rate_limit(self, domain: str):
    """Enforce rate limiting per domain"""
    # Ensures minimum delay between requests
```

### Robots.txt Checking (scraper/utils.py)

```python
def check_robots_txt(self, url: str) -> bool:
    """Check if scraping is allowed by robots.txt"""
    # Parses and caches robots.txt rules
```

### Retry Logic (scraper/utils.py)

```python
def fetch_url(self, url: str, ...) -> Optional[requests.Response]:
    """Fetch URL with retries and rate limiting"""
    # Exponential backoff, max retries
```

## Data Storage

### MongoDB (Raw Data)

- Original scraped content preserved
- Includes source metadata and timestamps
- Used for audit and reprocessing

### PostgreSQL (Normalized Data)

- Structured internship listings
- Deduplicated by source_id
- Contains extracted/processed information

## Privacy Considerations

### What We Collect

- Public internship posts and listings
- Publicly visible company/organization names
- Publicly posted locations and job descriptions

### What We Don't Collect

- Personal contact information
- Private messages or communications
- Data requiring authentication
- Information from restricted/private groups

### Data Usage

- **Purpose**: Aggregate internship opportunities for job seekers
- **Sharing**: Not sold or shared with third parties
- **Retention**: Configurable; can be periodically cleaned

## Compliance Recommendations

### Before Production Deployment

1. **Review Terms of Service**
   - Verify compliance with each source's ToS
   - Obtain written permission if required
   - Document legal review

2. **API Alternatives**
   - Check if official APIs exist (e.g., LinkedIn API, Twitter API)
   - Prefer APIs over scraping when available
   - API access may require partnership agreements

3. **Rate Limits**
   - Adjust rate limits per source requirements
   - Monitor server load impact
   - Implement circuit breakers

4. **Data Protection**
   - Comply with GDPR, CCPA, and local regulations
   - Implement data deletion procedures
   - Provide transparency about data collection

5. **Attribution**
   - Include source attribution in displayed data
   - Link back to original posts when possible
   - Respect copyright and intellectual property

## Monitoring and Logging

- All scraping activities are logged
- Errors and blocks are tracked
- Success rates monitored per source

## Ethical Concerns and Resolution

If you have concerns about our scraping practices:

1. **Review our code**: All scraping logic is open and transparent
2. **Contact us**: Report issues via GitHub issues
3. **Request removal**: Data can be removed upon request

## Updates

This document should be reviewed and updated:
- When adding new data sources
- When source ToS change
- Quarterly as best practice

## References

- [robots.txt specification](https://www.robotstxt.org/)
- [Web Scraping Best Practices](https://www.scrapehero.com/web-scraping-best-practices/)
- [GDPR Compliance](https://gdpr.eu/)

---

**Last Updated**: 2025-10-18
**Version**: 1.0
