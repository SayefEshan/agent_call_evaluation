#!/bin/bash

# Quick setup script for agent-evaluation system
# This script sets up everything needed for testing

set -e  # Exit on error

echo "=========================================="
echo "  Agent Evaluation - Quick Setup"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo -e "${RED}✗ Python not found${NC}"
    echo "Please install Python 3.11+"
    exit 1
fi

echo -e "${GREEN}✓ Python found: $(python --version)${NC}"

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo -e "${YELLOW}⚠ PostgreSQL not found${NC}"
    echo "Please install PostgreSQL"
    exit 1
fi

echo -e "${GREEN}✓ PostgreSQL found${NC}"

# Check if Docker is running
if ! docker ps &> /dev/null; then
    echo -e "${YELLOW}⚠ Docker is not running${NC}"
    echo "Please start Docker"
    exit 1
fi

echo -e "${GREEN}✓ Docker is running${NC}"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment exists${NC}"
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Copy .env.example if .env doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}⚠ Review .env and update if needed${NC}"
else
    echo -e "${GREEN}✓ .env file exists${NC}"
fi

# Start Redis
echo ""
echo "Starting Redis..."
docker-compose up -d
sleep 2
echo -e "${GREEN}✓ Redis started${NC}"

# Create database
echo ""
echo "Setting up database..."
DB_NAME="agent_evaluation"

# Check if database exists
if psql -U postgres -lqt | cut -d \| -f 1 | grep -qw $DB_NAME; then
    echo -e "${GREEN}✓ Database already exists${NC}"
else
    createdb -U postgres $DB_NAME
    echo -e "${GREEN}✓ Database created${NC}"
fi

# Run migrations
echo ""
echo "Running migrations..."
alembic upgrade head
echo -e "${GREEN}✓ Migrations applied${NC}"

# Load seed data
echo ""
echo "Loading seed data..."
python seed_data.py
echo -e "${GREEN}✓ Seed data loaded${NC}"

# Summary
echo ""
echo "=========================================="
echo "  Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Start the server:"
echo "   ${GREEN}uvicorn app.main:app --reload${NC}"
echo ""
echo "2. In another terminal, run tests:"
echo "   ${GREEN}python test_api.py${NC}"
echo ""
echo "3. Open API docs:"
echo "   ${GREEN}http://localhost:8000/docs${NC}"
echo ""
echo "See TESTING.md for detailed testing guide"
echo ""
