#!/bin/bash
# TrackFlow Setup & Run Script

echo "🚀 TrackFlow Setup Starting..."

cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install fastapi uvicorn sqlalchemy python-jose passlib python-multipart pydantic[email] python-dotenv bcrypt

echo "✅ Dependencies installed"

# Start the server
echo ""
echo "═══════════════════════════════════════════════════"
echo "  TrackFlow is starting on http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo "  Seed Admin: POST http://localhost:8000/api/auth/seed-admin"
echo "═══════════════════════════════════════════════════"
echo ""

uvicorn main:app --reload --host 0.0.0.0 --port 8000
