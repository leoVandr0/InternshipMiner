# InternshipMiner API Documentation

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

Currently no authentication required (development mode).

## Endpoints

### Internships

#### GET /internships/

Get list of internships with optional filters.

**Query Parameters:**

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| skip | int | Pagination offset | 0 |
| limit | int | Results per page (max 100) | 50 |
| source | string | Filter by source | twitter |
| location | string | Filter by location | harare |
| skill | string | Filter by skill | python |
| company | string | Filter by company | techzw |
| search | string | Full-text search | software engineer |

**Example:**

```bash
curl "http://localhost:8000/api/v1/internships/?location=harare&skill=python&limit=10"
```

**Response:**

```json
{
  "total": 42,
  "skip": 0,
  "limit": 10,
  "items": [
    {
      "id": 1,
      "source": "twitter",
      "source_id": "twitter_1234567890",
      "title": null,
      "company": "TechZW",
      "text": "We're hiring! Software Engineering Intern...",
      "location": "Harare, Zimbabwe",
      "posted_at": "2025-10-15T10:30:00Z",
      "skills": ["python", "react", "postgresql"],
      "url": "https://twitter.com/techzw/status/1234567890",
      "raw_data": {...},
      "created_at": "2025-10-18T12:00:00Z",
      "updated_at": "2025-10-18T12:00:00Z"
    }
  ]
}
```

#### GET /internships/{id}

Get a specific internship by ID.

**Example:**

```bash
curl http://localhost:8000/api/v1/internships/1
```

**Response:**

```json
{
  "id": 1,
  "source": "twitter",
  "title": "Software Engineering Intern",
  ...
}
```

#### GET /internships/stats/summary

Get summary statistics.

**Example:**

```bash
curl http://localhost:8000/api/v1/internships/stats/summary
```

**Response:**

```json
{
  "total_internships": 156,
  "by_source": [
    {"source": "twitter", "count": 45},
    {"source": "internshala", "count": 38},
    {"source": "linkedin", "count": 42},
    {"source": "university", "count": 31}
  ],
  "by_location": [
    {"location": "Harare, Zimbabwe", "count": 89},
    {"location": "Bulawayo, Zimbabwe", "count": 34},
    ...
  ],
  "by_company": [
    {"company": "TechZW", "count": 12},
    {"company": "DataCorp Zimbabwe", "count": 8},
    ...
  ]
}
```

#### GET /internships/stats/skills

Get top skills statistics.

**Query Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| limit | int | Number of top skills | 20 |

**Example:**

```bash
curl http://localhost:8000/api/v1/internships/stats/skills?limit=10
```

**Response:**

```json
{
  "total_unique_skills": 87,
  "top_skills": [
    {"skill": "python", "count": 45},
    {"skill": "javascript", "count": 38},
    {"skill": "react", "count": 32},
    {"skill": "sql", "count": 28},
    ...
  ]
}
```

### Scraper Control

#### POST /scraper/trigger/{source}

Trigger scraping for a specific source.

**Path Parameters:**

| Parameter | Values | Description |
|-----------|--------|-------------|
| source | twitter, internshala, linkedin, university, all | Source to scrape |

**Example:**

```bash
curl -X POST http://localhost:8000/api/v1/scraper/trigger/twitter
```

**Response:**

```json
{
  "status": "started",
  "source": "twitter",
  "task_id": "abc123-def456-ghi789",
  "message": "Twitter scraping task started"
}
```

#### GET /scraper/status/{task_id}

Get status of a scraping task.

**Example:**

```bash
curl http://localhost:8000/api/v1/scraper/status/abc123-def456-ghi789
```

**Response:**

```json
{
  "task_id": "abc123-def456-ghi789",
  "status": "SUCCESS",
  "result": {
    "status": "success",
    "count": 23
  }
}
```

**Task Status Values:**

- `PENDING`: Task is waiting to start
- `STARTED`: Task has started
- `SUCCESS`: Task completed successfully
- `FAILURE`: Task failed
- `RETRY`: Task is being retried

### Health & Info

#### GET /

Root endpoint with API info.

**Example:**

```bash
curl http://localhost:8000/
```

**Response:**

```json
{
  "name": "InternshipMiner API",
  "version": "1.0.0",
  "status": "running",
  "docs": "/docs"
}
```

#### GET /health

Health check endpoint.

**Example:**

```bash
curl http://localhost:8000/health
```

**Response:**

```json
{
  "status": "healthy"
}
```

## Interactive Documentation

Visit http://localhost:8000/docs for interactive Swagger UI documentation where you can:

- View all endpoints
- See request/response schemas
- Test endpoints directly in browser
- Download OpenAPI spec

## Error Responses

### 404 Not Found

```json
{
  "error": "Internship not found"
}
```

### 400 Bad Request

```json
{
  "status": "error",
  "message": "Unknown source: invalid. Valid sources: twitter, internshala, linkedin, university, all"
}
```

### 422 Validation Error

```json
{
  "detail": [
    {
      "loc": ["query", "limit"],
      "msg": "ensure this value is less than or equal to 100",
      "type": "value_error.number.not_le"
    }
  ]
}
```

## Rate Limiting

Currently no rate limiting in development mode.

Production deployments should implement:
- Request rate limits
- Authentication
- API keys

## CORS

Development mode allows all origins.

Production should restrict to specific domains.

## Examples

### Get all Python internships in Harare

```bash
curl "http://localhost:8000/api/v1/internships/?location=harare&skill=python"
```

### Search for "data science" internships

```bash
curl "http://localhost:8000/api/v1/internships/?search=data%20science"
```

### Trigger all scrapers and check status

```bash
# Trigger
RESULT=$(curl -X POST http://localhost:8000/api/v1/scraper/trigger/all)
TASK_ID=$(echo $RESULT | jq -r '.task_id')

# Check status
curl http://localhost:8000/api/v1/scraper/status/$TASK_ID
```

### Get internships from last 24 hours (via Python)

```python
import requests
from datetime import datetime, timedelta

url = "http://localhost:8000/api/v1/internships/"
response = requests.get(url)
data = response.json()

yesterday = datetime.now() - timedelta(days=1)

recent = [
    item for item in data['items']
    if item['posted_at'] and datetime.fromisoformat(item['posted_at'].replace('Z', '+00:00')) > yesterday
]

print(f"Found {len(recent)} internships from last 24 hours")
```

## Client Libraries

### Python

```python
import requests

class InternshipMinerClient:
    def __init__(self, base_url="http://localhost:8000/api/v1"):
        self.base_url = base_url

    def get_internships(self, **params):
        response = requests.get(f"{self.base_url}/internships/", params=params)
        return response.json()

    def trigger_scraper(self, source):
        response = requests.post(f"{self.base_url}/scraper/trigger/{source}")
        return response.json()

# Usage
client = InternshipMinerClient()
internships = client.get_internships(location="harare", skill="python")
```

### JavaScript

```javascript
const API_BASE = 'http://localhost:8000/api/v1';

async function getInternships(filters = {}) {
  const params = new URLSearchParams(filters);
  const response = await fetch(`${API_BASE}/internships/?${params}`);
  return response.json();
}

async function triggerScraper(source) {
  const response = await fetch(`${API_BASE}/scraper/trigger/${source}`, {
    method: 'POST'
  });
  return response.json();
}

// Usage
const internships = await getInternships({ location: 'harare', skill: 'python' });
```

## Webhooks (Future)

Future versions may support webhooks to notify when:
- New internships are added
- Scraping completes
- Specific skills are detected

## WebSocket Support (Future)

Future versions may add WebSocket support for:
- Real-time scraping updates
- Live dashboard updates
- Task progress streaming
