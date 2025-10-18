@echo off
REM InternshipMiner Startup Script for Windows

echo ==========================================
echo   InternshipMiner - Starting Services
echo ==========================================
echo.

REM Check if .env exists
if not exist .env (
    echo No .env file found. Copying from .env.example...
    copy .env.example .env
    echo Created .env file
) else (
    echo .env file exists
)

echo.
echo Starting services with Docker Compose...
echo.

REM Start all services
docker-compose up --build -d

echo.
echo Waiting for services to become healthy...
echo.

REM Wait for services
timeout /t 10 /nobreak > nul

REM Check service status
docker-compose ps

echo.
echo ==========================================
echo   InternshipMiner is starting up!
echo ==========================================
echo.
echo Access the application:
echo   Frontend:  http://localhost:5173
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo.
echo First startup may take 5-10 minutes.
echo Monitor logs with: docker-compose logs -f
echo.
echo To stop: docker-compose down
echo ==========================================
echo.

pause
