#!/bin/bash

# Quick setup and management script for AI Failure Forensics

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
print_banner() {
    echo -e "${GREEN}"
    echo "╔══════════════════════════════════════════════╗"
    echo "║     AI Failure Forensics Tool                ║"
    echo "║     Quick Management Script                  ║"
    echo "╚══════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_menu() {
    echo ""
    echo "Available Commands:"
    echo "  ./scripts.sh setup          - Initial setup"
    echo "  ./scripts.sh install        - Install dependencies"
    echo "  ./scripts.sh run-dev        - Run in development mode"
    echo "  ./scripts.sh run-docker     - Run with Docker Compose"
    echo "  ./scripts.sh test           - Run tests"
    echo "  ./scripts.sh lint           - Run linting"
    echo "  ./scripts.sh clean          - Clean up generated files"
    echo "  ./scripts.sh docs           - Generate documentation"
    echo ""
}

setup() {
    echo -e "${YELLOW}Setting up AI Failure Forensics...${NC}"
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        echo "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate venv
    source venv/bin/activate || . venv/Scripts/activate 2>/dev/null || true
    
    # Copy environment file
    if [ ! -f ".env" ]; then
        echo "Creating .env file from template..."
        cp .env.example .env
        echo -e "${YELLOW}⚠️  Please edit .env and add your OpenAI API key${NC}"
    fi
    
    echo -e "${GREEN}✓ Setup complete${NC}"
}

install() {
    echo -e "${YELLOW}Installing dependencies...${NC}"
    
    # Activate venv if not already
    if [ -z "$VIRTUAL_ENV" ]; then
        source venv/bin/activate || . venv/Scripts/activate 2>/dev/null || true
    fi
    
    # Backend dependencies
    cd backend
    pip install -r requirements.txt
    cd ..
    
    # Frontend dependencies
    cd frontend
    pip install -r requirements.txt
    cd ..
    
    echo -e "${GREEN}✓ Dependencies installed${NC}"
}

run_dev() {
    echo -e "${YELLOW}Starting development environment...${NC}"
    
    # Check if venv exists
    if [ ! -d "venv" ]; then
        echo "Virtual environment not found. Running setup..."
        setup
        install
    fi
    
    # Activate venv
    source venv/bin/activate || . venv/Scripts/activate 2>/dev/null || true
    
    # Start backend in background
    echo "Starting backend on http://localhost:8000..."
    cd backend
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > ../backend.log 2>&1 &
    BACKEND_PID=$!
    cd ..
    
    sleep 2
    
    # Check if backend started
    if ! kill -0 $BACKEND_PID 2>/dev/null; then
        echo -e "${RED}✗ Failed to start backend${NC}"
        cat backend.log
        exit 1
    fi
    
    # Start frontend
    echo "Starting frontend on http://localhost:8501..."
    cd frontend
    streamlit run streamlit_app.py > ../frontend.log 2>&1 &
    FRONTEND_PID=$!
    cd ..
    
    sleep 2
    
    echo -e "${GREEN}✓ Development environment started${NC}"
    echo ""
    echo "Services:"
    echo "  Backend API: http://localhost:8000"
    echo "  API Docs:    http://localhost:8000/docs"
    echo "  Dashboard:   http://localhost:8501"
    echo ""
    echo "Press Ctrl+C to stop"
    
    # Wait for interrupt
    wait $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
    
    # Cleanup
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
}

run_docker() {
    echo -e "${YELLOW}Starting with Docker Compose...${NC}"
    
    docker-compose -f docker/docker-compose.yml up -d
    
    echo -e "${GREEN}✓ Services started${NC}"
    echo ""
    echo "Services:"
    echo "  Dashboard:     http://localhost:8501"
    echo "  Backend API:   http://localhost:8000"
    echo "  API Docs:      http://localhost:8000/docs"
    echo "  Jaeger Traces: http://localhost:16686"
    echo ""
    echo "Stop with: docker-compose -f docker/docker-compose.yml down"
}

test() {
    echo -e "${YELLOW}Running tests...${NC}"
    
    # Activate venv if not already
    if [ -z "$VIRTUAL_ENV" ]; then
        source venv/bin/activate || . venv/Scripts/activate 2>/dev/null || true
    fi
    
    cd backend
    pip install pytest pytest-asyncio pytest-cov --quiet
    pytest tests/ -v --tb=short
    cd ..
    
    echo -e "${GREEN}✓ Tests complete${NC}"
}

lint() {
    echo -e "${YELLOW}Running linting...${NC}"
    
    # Activate venv if not already
    if [ -z "$VIRTUAL_ENV" ]; then
        source venv/bin/activate || . venv/Scripts/activate 2>/dev/null || true
    fi
    
    # Install linting tools
    pip install flake8 black isort pylint --quiet
    
    echo "Checking code style..."
    flake8 backend/app --max-line-length=120 || true
    
    echo "Checking imports..."
    isort --check-only backend/app || true
    
    echo -e "${GREEN}✓ Linting complete${NC}"
}

clean() {
    echo -e "${YELLOW}Cleaning up...${NC}"
    
    # Remove Python cache
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete
    find . -type f -name "*.pyo" -delete
    find . -type f -name ".DS_Store" -delete
    
    # Remove test artifacts
    rm -rf backend/.pytest_cache 2>/dev/null || true
    rm -rf frontend/.streamlit 2>/dev/null || true
    rm -rf .coverage 2>/dev/null || true
    rm -rf htmlcov 2>/dev/null || true
    rm -rf backend/*.log 2>/dev/null || true
    
    echo -e "${GREEN}✓ Cleanup complete${NC}"
}

docs() {
    echo -e "${YELLOW}Documentation files available:${NC}"
    echo ""
    ls -1 *.md 2>/dev/null | while read file; do
        echo "  - $file"
    done
    echo ""
    echo "To view:"
    echo "  cat README.md"
    echo "  cat GETTING_STARTED.md"
    echo "  cat API_EXAMPLES.md"
}

health_check() {
    echo -e "${YELLOW}Checking system health...${NC}"
    echo ""
    
    # Check Python
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version)
        echo -e "${GREEN}✓${NC} Python: $PYTHON_VERSION"
    else
        echo -e "${RED}✗${NC} Python not found"
    fi
    
    # Check venv
    if [ -d "venv" ]; then
        echo -e "${GREEN}✓${NC} Virtual environment exists"
    else
        echo -e "${RED}✗${NC} Virtual environment not found (run: ./scripts.sh setup)"
    fi
    
    # Check .env
    if [ -f ".env" ]; then
        echo -e "${GREEN}✓${NC} Environment file found"
    else
        echo -e "${RED}✗${NC} Environment file not found"
    fi
    
    # Check API
    if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} Backend API running"
    else
        echo -e "${YELLOW}⚠${NC}  Backend API not running"
    fi
    
    # Check Dashboard
    if curl -s http://localhost:8501 > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} Frontend dashboard running"
    else
        echo -e "${YELLOW}⚠${NC}  Frontend dashboard not running"
    fi
    
    echo ""
}

# Main
print_banner

# Check for arguments
if [ $# -eq 0 ]; then
    print_menu
    health_check
else
    case $1 in
        setup)
            setup
            ;;
        install)
            install
            ;;
        run-dev)
            run_dev
            ;;
        run-docker)
            run_docker
            ;;
        test)
            test
            ;;
        lint)
            lint
            ;;
        clean)
            clean
            ;;
        docs)
            docs
            ;;
        health)
            health_check
            ;;
        *)
            echo -e "${RED}Unknown command: $1${NC}"
            print_menu
            exit 1
            ;;
    esac
fi
