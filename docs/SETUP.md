# InternshipMiner Setup Guide

## Prerequisites

- **Docker** (version 20.10+)
- **Docker Compose** (version 2.0+)
- **Git**
- At least **8GB RAM** available for Docker
- **20GB** free disk space

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd InternshipMiner
```

### 2. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` if you want to customize settings (optional for local development).

### 3. Start All Services

```bash
docker-compose up --build
```

This will:
- Build the backend and frontend containers
- Start PostgreSQL, MongoDB, and Redis
- Launch the FastAPI backend
- Start Celery worker and beat scheduler
- Launch the React frontend dev server

### 4. Wait for Services to Initialize

First startup takes 5-10 minutes to:
- Download Docker images
- Install Python packages
- Install Node modules
- Download spaCy model
- Initialize databases

Watch the logs for:
```
internship_backend    | INFO:     Application startup complete
internship_frontend   | VITE ready in X ms
```

### 5. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Manual Scraping

Trigger scrapers manually via the API:

```bash
# Scrape Twitter
curl -X POST http://localhost:8000/api/v1/scraper/trigger/twitter

# Scrape all sources
curl -X POST http://localhost:8000/api/v1/scraper/trigger/all
```

Or use the buttons in the frontend dashboard.

## Verify Installation

### Check Services

```bash
docker-compose ps
```

All services should be "Up" and healthy.

### Check Logs

```bash
# Backend logs
docker-compose logs backend

# Worker logs
docker-compose logs celery_worker

# Frontend logs
docker-compose logs frontend
```

### Test API

```bash
# Health check
curl http://localhost:8000/health

# Get internships (should return empty initially)
curl http://localhost:8000/api/v1/internships/
```

## Development Workflow

### Backend Development

The backend code is mounted as a volume, so changes are automatically reloaded:

```bash
# Edit files in backend/
# Uvicorn will auto-reload
```

To run tests:

```bash
docker-compose exec backend pytest tests/ -v
```

### Frontend Development

The frontend also auto-reloads:

```bash
# Edit files in frontend/src/
# Vite will hot-reload
```

### Database Access

**PostgreSQL:**
```bash
docker-compose exec postgres psql -U internship_user -d internship_db
```

**MongoDB:**
```bash
docker-compose exec mongo mongosh -u mongo_user -p mongo_pass
```

**Redis:**
```bash
docker-compose exec redis redis-cli
```

## Scheduled Tasks

Celery Beat runs these tasks automatically:

- **Twitter scraping**: Every hour
- **Internshala scraping**: Daily at 9 AM UTC
- **LinkedIn scraping**: Daily at 10 AM UTC
- **University scraping**: Weekly on Mondays at 8 AM UTC

To modify schedules, edit `backend/app/celery_app.py`.

## Troubleshooting

### Services Won't Start

**Check Docker resources:**
```bash
docker system df
docker system prune  # Clean up unused data
```

**Check port conflicts:**
```bash
# On Linux/Mac
sudo lsof -i :5173
sudo lsof -i :8000
sudo lsof -i :5432

# On Windows
netstat -ano | findstr :5173
netstat -ano | findstr :8000
```

### Database Connection Errors

**Wait for health checks:**
Services depend on database health checks. First startup takes longer.

**Reset databases:**
```bash
docker-compose down -v  # WARNING: Deletes all data
docker-compose up --build
```

### Celery Worker Not Running Tasks

**Check worker logs:**
```bash
docker-compose logs celery_worker
```

**Check Redis connection:**
```bash
docker-compose exec redis redis-cli ping
# Should return PONG
```

### Frontend Can't Connect to Backend

**Check API URL:**
In `frontend/.env`:
```
VITE_API_URL=http://localhost:8000
```

**Check CORS:**
Backend allows all origins in development (see `backend/app/main.py`).

### spaCy Model Not Found

**Download manually:**
```bash
docker-compose exec backend python -m spacy download en_core_web_sm
docker-compose restart backend
docker-compose restart celery_worker
```

## Production Deployment

⚠️ **This setup is for local development only.**

For production:

1. **Use production-grade settings**:
   - Change all default passwords
   - Enable SSL/TLS
   - Restrict CORS origins
   - Use environment variables for secrets

2. **Use production-ready databases**:
   - Managed PostgreSQL (AWS RDS, etc.)
   - Managed MongoDB (Atlas, etc.)
   - Managed Redis (ElastiCache, etc.)

3. **Build optimized frontend**:
   ```bash
   cd frontend
   npm run build
   # Serve static files with Nginx
   ```

4. **Use production WSGI server**:
   - Gunicorn with Uvicorn workers
   - Multiple worker processes

5. **Add monitoring**:
   - Sentry for error tracking
   - Prometheus for metrics
   - Log aggregation

6. **Review legal compliance**:
   - See `docs/scraping_ethics.md`
   - Verify Terms of Service for each source

## Stopping the Application

### Graceful Shutdown

```bash
docker-compose down
```

### Stop and Remove Volumes (Delete All Data)

```bash
docker-compose down -v
```

### Stop Without Removing Containers

```bash
docker-compose stop
```

## Next Steps

- Read `docs/scraping_ethics.md` for compliance information
- Explore the API at http://localhost:8000/docs
- Customize scrapers in `scraper/` directory
- Add skills to `nlp/skills_list.txt`
- Modify the frontend in `frontend/src/`

## Support

- Check logs: `docker-compose logs <service>`
- GitHub Issues: Report bugs and request features
- Documentation: See other files in `docs/`
