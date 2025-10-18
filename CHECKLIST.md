# InternshipMiner - Setup & Verification Checklist

Use this checklist to ensure InternshipMiner is properly set up and running.

## Pre-Launch Checklist

### Prerequisites

- [ ] Docker installed (version 20.10+)
  ```bash
  docker --version
  ```

- [ ] Docker Compose installed (version 2.0+)
  ```bash
  docker-compose --version
  ```

- [ ] At least 8GB RAM available for Docker
  - Windows/Mac: Check Docker Desktop settings
  - Linux: `free -h`

- [ ] At least 20GB free disk space
  ```bash
  df -h  # Linux/Mac
  ```

### Initial Setup

- [ ] Clone or download the repository
- [ ] Navigate to project directory
  ```bash
  cd InternshipMiner
  ```

- [ ] Copy environment file
  ```bash
  cp .env.example .env
  ```

- [ ] Review `.env` file (optional customization)
  - Database credentials
  - Scraper settings
  - Search queries

## Launch Checklist

### Start Services

- [ ] Start all services
  ```bash
  # Windows
  start.bat

  # Linux/Mac
  chmod +x start.sh
  ./start.sh

  # Or manually
  docker-compose up --build
  ```

- [ ] Wait 5-10 minutes for initial setup
  - First run downloads images
  - Installs dependencies
  - Initializes databases

### Verify Services

- [ ] Check all services are running
  ```bash
  docker-compose ps
  ```
  All services should show "Up" status

- [ ] Verify individual services:

  **PostgreSQL:**
  - [ ] Status: Up (healthy)
  - [ ] Port: 5432
  ```bash
  docker-compose logs postgres | grep "ready to accept connections"
  ```

  **MongoDB:**
  - [ ] Status: Up (healthy)
  - [ ] Port: 27017
  ```bash
  docker-compose logs mongo | grep "Waiting for connections"
  ```

  **Redis:**
  - [ ] Status: Up (healthy)
  - [ ] Port: 6379
  ```bash
  docker-compose exec redis redis-cli ping
  # Should return: PONG
  ```

  **Backend:**
  - [ ] Status: Up
  - [ ] Port: 8000
  ```bash
  docker-compose logs backend | grep "Application startup complete"
  ```

  **Frontend:**
  - [ ] Status: Up
  - [ ] Port: 5173
  ```bash
  docker-compose logs frontend | grep "ready in"
  ```

  **Celery Worker:**
  - [ ] Status: Up
  ```bash
  docker-compose logs celery_worker | grep "ready"
  ```

  **Celery Beat:**
  - [ ] Status: Up
  ```bash
  docker-compose logs celery_beat | grep "beat: Starting"
  ```

## Functionality Checklist

### API Verification

- [ ] Health check endpoint works
  ```bash
  curl http://localhost:8000/health
  # Expected: {"status":"healthy"}
  ```

- [ ] Root endpoint works
  ```bash
  curl http://localhost:8000/
  # Expected: JSON with API info
  ```

- [ ] API docs accessible
  - [ ] Visit http://localhost:8000/docs
  - [ ] Swagger UI loads
  - [ ] Endpoints listed

- [ ] Internships endpoint works
  ```bash
  curl http://localhost:8000/api/v1/internships/
  # Expected: {"total":0,"skip":0,"limit":50,"items":[]}
  ```

### Frontend Verification

- [ ] Dashboard loads
  - [ ] Visit http://localhost:5173
  - [ ] Page displays without errors

- [ ] Statistics section visible
  - [ ] Shows "Total Internships: 0" initially

- [ ] Scraper controls visible
  - [ ] Five buttons displayed
  - [ ] Twitter, Internshala, LinkedIn, Universities, All Sources

- [ ] Filters section visible
  - [ ] Search input
  - [ ] Source dropdown
  - [ ] Location input
  - [ ] Skill input

### Scraping Verification

- [ ] Manual scrape works (choose one)

  **Via Dashboard:**
  - [ ] Click "All Sources" button
  - [ ] Status message appears
  - [ ] Wait 30-60 seconds
  - [ ] Refresh page
  - [ ] Internships appear

  **Via API:**
  ```bash
  curl -X POST http://localhost:8000/api/v1/scraper/trigger/all
  # Save the task_id from response

  # Check status (replace TASK_ID)
  curl http://localhost:8000/api/v1/scraper/status/TASK_ID
  ```

- [ ] Check worker logs for activity
  ```bash
  docker-compose logs celery_worker -f
  # Should show scraping activity
  ```

- [ ] Verify data was saved

  **Check MongoDB (raw data):**
  ```bash
  docker-compose exec mongo mongosh -u mongo_user -p mongo_pass
  use internship_raw
  db.raw_posts.countDocuments()
  # Should be > 0
  exit
  ```

  **Check PostgreSQL (normalized):**
  ```bash
  docker-compose exec postgres psql -U internship_user -d internship_db -c "SELECT COUNT(*) FROM internships;"
  # Should be > 0
  ```

### Dashboard Features

- [ ] Listings appear after scraping
- [ ] Listing cards display properly
  - [ ] Title or "Internship Opportunity"
  - [ ] Source badge (color-coded)
  - [ ] Company name
  - [ ] Location
  - [ ] Posted date
  - [ ] Text content
  - [ ] Skills tags
  - [ ] "View Original" link

- [ ] Filters work
  - [ ] Filter by source
  - [ ] Filter by location
  - [ ] Filter by skill
  - [ ] Search text

- [ ] Pagination works
  - [ ] "Next" button (when >20 items)
  - [ ] "Previous" button
  - [ ] Page count display

- [ ] Charts display (if data available)
  - [ ] Pie chart by source
  - [ ] Bar chart by location
  - [ ] Bar chart by company

### NLP Verification

- [ ] Skills extracted from posts
  ```bash
  curl http://localhost:8000/api/v1/internships/stats/skills
  # Should show list of skills if data exists
  ```

- [ ] Skills appear in listing cards

### Database Verification

- [ ] PostgreSQL tables created
  ```bash
  docker-compose exec postgres psql -U internship_user -d internship_db -c "\dt"
  # Should show: internships table
  ```

- [ ] MongoDB collections created
  ```bash
  docker-compose exec mongo mongosh -u mongo_user -p mongo_pass
  use internship_raw
  show collections
  # Should show: raw_posts
  exit
  ```

### Scheduled Tasks

- [ ] Celery beat is scheduling tasks
  ```bash
  docker-compose logs celery_beat | grep "Scheduler"
  # Should show scheduled tasks
  ```

- [ ] Check next scheduled run
  ```bash
  docker-compose logs celery_beat | grep "twitter"
  # Should show schedule for Twitter scraping
  ```

## Testing Checklist

- [ ] Run backend tests
  ```bash
  docker-compose exec backend pytest tests/ -v
  # All tests should pass
  ```

- [ ] Check test output
  - [ ] test_scraper.py tests pass
  - [ ] test_nlp.py tests pass

## Troubleshooting Checklist

### If services won't start:

- [ ] Check Docker daemon is running
  ```bash
  docker info
  ```

- [ ] Check for port conflicts
  ```bash
  # Windows
  netstat -ano | findstr "5173 8000 5432 27017"

  # Linux/Mac
  lsof -i :5173 -i :8000 -i :5432 -i :27017
  ```

- [ ] Clean and restart
  ```bash
  docker-compose down -v
  docker system prune -f
  docker-compose up --build
  ```

### If database connections fail:

- [ ] Wait longer (health checks take time)
- [ ] Check database logs
  ```bash
  docker-compose logs postgres
  docker-compose logs mongo
  ```

- [ ] Verify credentials in `.env` match docker-compose.yml

### If scraping returns no results:

- [ ] Check worker logs for errors
  ```bash
  docker-compose logs celery_worker
  ```

- [ ] Verify internet connectivity
- [ ] Some scrapers may return demo data (expected)
- [ ] Twitter/Internshala may need adjustment for real sites

### If frontend can't connect to backend:

- [ ] Wait for backend to fully start
- [ ] Check backend is running:
  ```bash
  curl http://localhost:8000/health
  ```

- [ ] Check browser console for errors
- [ ] Verify VITE_API_URL in frontend environment

### If NLP processing fails:

- [ ] Verify spaCy model installed
  ```bash
  docker-compose exec backend python -c "import spacy; spacy.load('en_core_web_sm')"
  ```

- [ ] Reinstall if needed:
  ```bash
  docker-compose exec backend python -m spacy download en_core_web_sm
  docker-compose restart backend celery_worker
  ```

## Post-Setup Checklist

### Optional Customizations

- [ ] Add more skills to `nlp/skills_list.txt`
- [ ] Modify scraping schedules in `backend/app/celery_app.py`
- [ ] Update search queries in `.env`
- [ ] Add university URLs in `.env`

### Review Documentation

- [ ] Read `README.md` for overview
- [ ] Review `docs/API.md` for API details
- [ ] Check `docs/scraping_ethics.md` for compliance
- [ ] Understand `docs/SETUP.md` for advanced setup

### Production Preparation (if deploying)

- [ ] Change all default passwords in `.env`
- [ ] Review and restrict CORS origins
- [ ] Set up SSL/TLS certificates
- [ ] Configure production WSGI server (Gunicorn)
- [ ] Build optimized frontend (`npm run build`)
- [ ] Set up reverse proxy (Nginx)
- [ ] Enable authentication/authorization
- [ ] Add monitoring (Sentry, logs)
- [ ] Review Terms of Service for all sources
- [ ] Implement API rate limiting
- [ ] Set up automated backups

## Success Criteria

✅ All services running and healthy
✅ API responding to requests
✅ Frontend loading in browser
✅ Manual scraping works
✅ Data saved to both databases
✅ NLP extracting skills
✅ Dashboard displays listings
✅ Filters and pagination working
✅ Charts displaying
✅ Tests passing

## Quick Reference

**Start:**
```bash
docker-compose up
```

**Stop:**
```bash
docker-compose down
```

**Restart a service:**
```bash
docker-compose restart backend
```

**View logs:**
```bash
docker-compose logs -f [service_name]
```

**Run tests:**
```bash
docker-compose exec backend pytest tests/ -v
```

**Access databases:**
```bash
# PostgreSQL
docker-compose exec postgres psql -U internship_user -d internship_db

# MongoDB
docker-compose exec mongo mongosh -u mongo_user -p mongo_pass

# Redis
docker-compose exec redis redis-cli
```

**Trigger scraping:**
```bash
curl -X POST http://localhost:8000/api/v1/scraper/trigger/all
```

**Check service status:**
```bash
docker-compose ps
```

---

**All checkboxes completed?**
Congratulations! InternshipMiner is fully operational! 🎉

**Issues remaining?**
Check the troubleshooting section above or review logs.
