#!/bin/bash

# InternshipMiner Startup Script

echo "=========================================="
echo "  InternshipMiner - Starting Services"
echo "=========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running."
    echo "Please start Docker and try again."
    exit 1
fi

echo "✓ Docker is running"

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Copying from .env.example..."
    cp .env.example .env
    echo "✓ Created .env file"
else
    echo "✓ .env file exists"
fi

echo ""
echo "Starting services with Docker Compose..."
echo ""

# Start all services
docker-compose up --build -d

echo ""
echo "Waiting for services to become healthy..."
echo ""

# Wait for services
sleep 10

# Check service status
docker-compose ps

echo ""
echo "=========================================="
echo "  InternshipMiner is starting up!"
echo "=========================================="
echo ""
echo "Access the application:"
echo "  Frontend:  http://localhost:5173"
echo "  Backend:   http://localhost:8000"
echo "  API Docs:  http://localhost:8000/docs"
echo ""
echo "First startup may take 5-10 minutes."
echo "Monitor logs with: docker-compose logs -f"
echo ""
echo "To stop: docker-compose down"
echo "=========================================="
