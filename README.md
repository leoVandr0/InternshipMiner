# InternshipMiner

A web data-mining tool that collects, processes, and displays internship opportunities from multiple public sources.

## Features

- **Multi-source scraping**: Twitter/X, LinkedIn, Internshala, and university career pages
- **Dual database architecture**: MongoDB for raw posts, PostgreSQL for normalized listings
- **NLP pipeline**: spaCy-based skill extraction and metadata normalization
- **REST API**: FastAPI backend with async support
- **Dashboard**: React frontend with charts and search
- **Scheduled tasks**: Celery workers with Redis for automated scraping

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│  Scrapers   │────▶│   MongoDB    │     │  PostgreSQL  │
│  (Celery)   │     │  (raw posts) │     │ (normalized) │
└─────────────┘     └──────────────┘     └──────────────┘
                           │                      │
                           └──────┬───────────────┘
                                  ▼
                          ┌──────────────┐
                          │  FastAPI     │
                          │  Backend     │
                          └──────────────┘
                                  │
                                  ▼
                          ┌──────────────┐
                          │  React       │
                          │  Dashboard   │
                          └──────────────┘
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- 8GB+ RAM recommended

### Setup

1. Clone the repository
2. Copy environment template:
   ```bash
   cp .env.example .env
   ```

3. Start all services:
   ```bash
   docker-compose up --build
   ```

4. Access the application:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### First Run

The scrapers will automatically run on a schedule. To trigger manual scraping:

```bash
curl -X POST http://localhost:8000/api/v1/scraper/trigger/twitter
curl -X POST http://localhost:8000/api/v1/scraper/trigger/internshala
```

## Project Structure

```
InternshipMiner/
├── backend/           # FastAPI application
│   ├── app/
│   │   ├── api/      # API routes
│   │   ├── models/   # Database models
│   │   ├── db/       # Database connections
│   │   └── main.py
│   └── tests/
├── scraper/          # Scraping modules
│   ├── twitter.py
│   ├── internshala.py
│   ├── linkedin_fallback.py
│   └── university_page.py
├── nlp/              # NLP pipeline
│   ├── processor.py
│   └── skills_list.txt
├── frontend/         # React dashboard
│   └── src/
├── data/             # Sample data
└── docs/             # Documentation
```

## Development

### Backend Development

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

### Run Tests

```bash
cd backend
pytest tests/
```

## Data Sources

- **Twitter/X**: Public tweets via snscrape
- **Internshala**: Job board scraping
- **LinkedIn**: Fallback public post scraping
- **University Pages**: Career pages from Zimbabwean universities

## Ethics & Compliance

- Only public data is collected
- robots.txt compliance enforced
- Rate limiting and respectful scraping
- See `docs/scraping_ethics.md` for details

## Environment Variables

See `.env.example` for all configuration options.

## License

MIT
