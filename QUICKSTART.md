# InternshipMiner - Quick Start

Get InternshipMiner running in 5 minutes!

## Prerequisites

- Docker and Docker Compose installed
- 8GB+ RAM available
- 20GB free disk space

## Start the Application

### Windows

Double-click `start.bat` or run:

```cmd
start.bat
```

### Linux/Mac

```bash
chmod +x start.sh
./start.sh
```

### Manual Start

```bash
# Copy environment file
cp .env.example .env

# Start all services
docker-compose up --build
```

## Access the Application

Wait 5-10 minutes for first startup, then access:

- **Dashboard**: http://localhost:5173
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## First Steps

1. **Open the Dashboard** at http://localhost:5173

2. **Trigger Manual Scraping**:
   - Click the scraper buttons in the dashboard, or
   - Use the API:
   ```bash
   curl -X POST http://localhost:8000/api/v1/scraper/trigger/all
   ```

3. **View Internships**:
   - Listings appear in the dashboard after scraping
   - Use filters to search by source, location, skill

4. **Explore the API**:
   - Visit http://localhost:8000/docs
   - Try different endpoints

## What's Running?

- **Frontend** (React + Vite): Port 5173
- **Backend** (FastAPI): Port 8000
- **PostgreSQL**: Port 5432
- **MongoDB**: Port 27017
- **Redis**: Port 6379
- **Celery Worker**: Background scraping
- **Celery Beat**: Scheduled tasks

## Scheduled Scraping

Automatic scraping runs:
- **Twitter**: Every hour
- **Internshala**: Daily at 9 AM UTC
- **LinkedIn**: Daily at 10 AM UTC
- **Universities**: Weekly (Mondays at 8 AM UTC)

## Common Commands

```bash
# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs backend
docker-compose logs celery_worker

# Stop services
docker-compose down

# Restart a service
docker-compose restart backend

# Run tests
docker-compose exec backend pytest tests/ -v
```

## Troubleshooting

### Services won't start?

```bash
# Check Docker is running
docker info

# Clean up and restart
docker-compose down -v
docker-compose up --build
```

### Frontend can't connect to backend?

- Wait 5-10 minutes for all services to fully start
- Check logs: `docker-compose logs backend`
- Verify backend is healthy: `curl http://localhost:8000/health`

### No internships showing?

- Trigger manual scraping using dashboard buttons
- Check worker logs: `docker-compose logs celery_worker`
- Some scrapers may need internet access or may return demo data

## Next Steps

- Read full documentation in `docs/SETUP.md`
- Review scraping ethics in `docs/scraping_ethics.md`
- Customize skills in `nlp/skills_list.txt`
- Modify scraper settings in `.env`

## Stop the Application

```bash
docker-compose down
```

To delete all data:

```bash
docker-compose down -v
```

## Need Help?

- Check logs: `docker-compose logs <service_name>`
- Read `docs/SETUP.md` for detailed setup
- Review `README.md` for architecture overview
- Report issues on GitHub

---

Enjoy using InternshipMiner! 🚀
