# 🚀 START HERE - InternshipMiner Quick Navigation

Welcome to **InternshipMiner**! This guide will help you get started immediately.

---

## ⚡ Quick Start (Choose Your Path)

### 🏃 Path 1: I Want to Run It NOW (5 minutes)

1. **Windows Users:**
   ```cmd
   start.bat
   ```

2. **Mac/Linux Users:**
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

3. **Wait 5-10 minutes**, then visit:
   - Dashboard: http://localhost:5173
   - API Docs: http://localhost:8000/docs

4. Click **"All Sources"** button to trigger scraping

✅ **Done!** You're running InternshipMiner.

---

### 📚 Path 2: I Want to Understand First

Read these in order:

1. **[README.md](README.md)** - What is InternshipMiner?
2. **[QUICKSTART.md](QUICKSTART.md)** - Detailed quick start
3. **[STRUCTURE.txt](STRUCTURE.txt)** - File organization
4. **[docs/SETUP.md](docs/SETUP.md)** - Complete setup guide

---

### 🔧 Path 3: I'm a Developer

1. **Review the architecture:**
   - [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

2. **Check the API:**
   - [docs/API.md](docs/API.md)

3. **Run the tests:**
   ```bash
   docker-compose up -d
   docker-compose exec backend pytest tests/ -v
   ```

4. **Start customizing:**
   - Scrapers: `scraper/*.py`
   - NLP: `nlp/processor.py`
   - Frontend: `frontend/src/`

---

### ✅ Path 4: I Want to Verify Everything Works

Follow this checklist:

1. **[CHECKLIST.md](CHECKLIST.md)** - Step-by-step verification

---

## 📋 What's Included?

### Core Components

| Component | Description | Status |
|-----------|-------------|--------|
| 🕷️ **4 Scrapers** | Twitter, LinkedIn, Internshala, Universities | ✅ Ready |
| 🧠 **NLP Pipeline** | Skills extraction with spaCy | ✅ Ready |
| 🔌 **REST API** | FastAPI with auto-docs | ✅ Ready |
| 🎨 **Dashboard** | React with charts | ✅ Ready |
| 🗄️ **Databases** | PostgreSQL + MongoDB | ✅ Ready |
| 🐳 **Docker Setup** | 7 services orchestrated | ✅ Ready |
| 📖 **Documentation** | 10+ docs | ✅ Ready |
| 🧪 **Tests** | Scraper + NLP tests | ✅ Ready |

---

## 🎯 Common Tasks

### Run the Application

```bash
docker-compose up
```

### Stop the Application

```bash
docker-compose down
```

### View Logs

```bash
docker-compose logs -f [service_name]
```

### Trigger Scraping Manually

```bash
curl -X POST http://localhost:8000/api/v1/scraper/trigger/all
```

### Run Tests

```bash
docker-compose exec backend pytest tests/ -v
```

### Access Databases

```bash
# PostgreSQL
docker-compose exec postgres psql -U internship_user -d internship_db

# MongoDB
docker-compose exec mongo mongosh -u mongo_user -p mongo_pass
```

---

## 📁 Key Files at a Glance

### 🚀 Getting Started
- **start.sh / start.bat** - One-click startup scripts
- **QUICKSTART.md** - 5-minute setup guide
- **.env.example** - Configuration template

### 📖 Documentation
- **README.md** - Project overview
- **PROJECT_SUMMARY.md** - Technical deep dive
- **CHECKLIST.md** - Verification steps
- **docs/SETUP.md** - Detailed setup
- **docs/API.md** - API reference
- **docs/scraping_ethics.md** - Ethics & compliance

### 🐳 Deployment
- **docker-compose.yml** - Orchestration file
- **backend/Dockerfile** - Backend container
- **frontend/Dockerfile** - Frontend container

### 💻 Code
- **backend/app/main.py** - FastAPI application
- **scraper/*.py** - Scraping modules (4 sources)
- **nlp/processor.py** - Skills extraction
- **frontend/src/App.jsx** - React application

---

## 🎓 Learning Path

### Beginner
1. Read README.md
2. Run start.bat/start.sh
3. Explore the dashboard
4. Try the API at /docs

### Intermediate
1. Review PROJECT_SUMMARY.md
2. Understand the architecture
3. Explore the code
4. Modify skills list

### Advanced
1. Add a new data source
2. Customize NLP pipeline
3. Modify frontend
4. Deploy to production

---

## 🆘 Help & Troubleshooting

### Services Won't Start?

```bash
# Check Docker is running
docker info

# Clean restart
docker-compose down -v
docker-compose up --build
```

### Frontend Can't Connect?

- Wait 5-10 minutes for all services to start
- Check: `curl http://localhost:8000/health`
- View logs: `docker-compose logs backend`

### No Internships Showing?

- Click "All Sources" button to trigger scraping
- Wait 30-60 seconds
- Check worker logs: `docker-compose logs celery_worker`

### More Help

- **Detailed troubleshooting**: [docs/SETUP.md](docs/SETUP.md)
- **Complete checklist**: [CHECKLIST.md](CHECKLIST.md)
- **View logs**: `docker-compose logs -f`

---

## 🌟 What Can I Do With This?

### Out of the Box

✅ Scrape internships from 4 sources
✅ Extract skills automatically
✅ Search and filter internships
✅ View statistics and charts
✅ Trigger manual scraping
✅ Schedule automatic scraping

### With Customization

🔧 Add more data sources
🔧 Customize skills extraction
🔧 Modify scraping schedules
🔧 Add new features to dashboard
🔧 Deploy to production
🔧 Add authentication
🔧 Enable email alerts

---

## 📊 System Architecture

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

---

## 🎯 First Steps Checklist

- [ ] Read this file (START_HERE.md) ← You are here!
- [ ] Run the application (start.bat / start.sh)
- [ ] Wait for services to start (5-10 min)
- [ ] Open dashboard (http://localhost:5173)
- [ ] Trigger scraping ("All Sources" button)
- [ ] Explore the listings
- [ ] Try the API (http://localhost:8000/docs)
- [ ] Review the documentation

---

## 💡 Tips

### Development Tips

- Frontend auto-reloads when you edit `frontend/src/`
- Backend auto-reloads when you edit `backend/app/`
- Add skills to `nlp/skills_list.txt` (one per line)
- Modify schedules in `backend/app/celery_app.py`

### Performance Tips

- First startup takes 5-10 minutes (downloads + installs)
- Subsequent startups are faster (<2 minutes)
- Scraping 4 sources takes ~1 minute
- Dashboard loads in <2 seconds

### Production Tips

- Change all passwords in `.env`
- Enable authentication
- Use managed databases
- Build frontend for production
- Set up SSL/TLS
- Review Terms of Service for each source

---

## 🔗 Quick Links

### Web Access
- [Dashboard](http://localhost:5173) - Main interface
- [API](http://localhost:8000) - REST API
- [API Docs](http://localhost:8000/docs) - Interactive docs

### Documentation
- [README](README.md) - Overview
- [Quick Start](QUICKSTART.md) - Setup
- [API Reference](docs/API.md) - Endpoints
- [Setup Guide](docs/SETUP.md) - Details
- [Ethics](docs/scraping_ethics.md) - Compliance

### Development
- [Project Summary](PROJECT_SUMMARY.md) - Architecture
- [Structure](STRUCTURE.txt) - File tree
- [Checklist](CHECKLIST.md) - Verification

---

## ✨ Ready to Begin?

### Absolute Quickest Start

```bash
# Windows
start.bat

# Mac/Linux
./start.sh
```

Then visit: http://localhost:5173

### Slightly Slower But More Control

```bash
cp .env.example .env
docker-compose up --build
```

Then visit: http://localhost:5173

---

## 📞 Support

**Issues?** Check these in order:

1. [CHECKLIST.md](CHECKLIST.md) - Verification steps
2. [docs/SETUP.md](docs/SETUP.md) - Troubleshooting section
3. `docker-compose logs -f` - View real-time logs
4. GitHub Issues - Report bugs

---

## 🎉 That's It!

You now know where everything is. Choose your path above and start exploring!

**Most Popular Choice:** Run `start.bat` or `./start.sh` and visit http://localhost:5173

**Happy internship mining! 🚀**

---

*Generated: 2025-10-18*
*Project: InternshipMiner v1.0*
*Status: Complete and Ready to Run*
