# Getting Started Guide

This guide will help you set up and run the AI Failure Forensics Tool locally.

## Prerequisites

Before you start, ensure you have:

- **Python 3.11 or higher** - [Download](https://www.python.org/downloads/)
- **Git** - [Download](https://git-scm.com/download/)
- **PostgreSQL** (optional, SQLite is default) - [Download](https://www.postgresql.org/download/)
- **OpenAI API Key** - Get one from [OpenAI](https://platform.openai.com/api-keys)
- **Docker & Docker Compose** (optional, for containerized setup) - [Download](https://www.docker.com/products/docker-desktop)

## Option 1: Local Development Setup (Recommended for Development)

### Step 1: Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd ai-failure-forensics

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 2: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key
# On Windows:
notepad .env
# On macOS/Linux:
nano .env
```

Edit the `.env` file and ensure:
```
OPENAI_API_KEY=sk-your-actual-key-here
DATABASE_URL=sqlite:///./forensics.db
OTEL_ENABLED=false  # Can be true if you have OTEL collector
```

### Step 3: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
cd ..
```

### Step 4: Initialize Database

```bash
# The database will be auto-initialized when you first run the backend
# But you can verify it works by running a quick Python check
cd backend
python -c "from app.database.session import SessionLocal; db = SessionLocal(); print('Database connected successfully')"
cd ..
```

### Step 5: Run Backend

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see output like:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Step 6: Run Frontend (in a new terminal)

```bash
# Activate virtual environment again if needed
# On Windows: venv\Scripts\activate
# On macOS/Linux: source venv/bin/activate

# Install frontend dependencies
cd frontend
pip install -r requirements.txt

# Run Streamlit
streamlit run streamlit_app.py
```

You should see:
```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
```

### Step 7: Access the Application

- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8501

## Option 2: Docker Compose Setup (Recommended for Production)

### Step 1: Prepare Environment

```bash
# Clone and setup
git clone <repository-url>
cd ai-failure-forensics

# Copy and edit environment file
cp .env.example .env
# Edit .env with your OpenAI API key
```

### Step 2: Start Services

```bash
# Make sure Docker Desktop is running, then:
docker-compose -f docker/docker-compose.yml up -d
```

This will start:
- PostgreSQL database on port 5432
- FastAPI backend on port 8000
- Streamlit frontend on port 8501
- OpenTelemetry collector on port 4317
- Jaeger UI on port 16686

### Step 3: Verify Services

```bash
# Check if all services are running
docker-compose -f docker/docker-compose.yml ps

# View logs
docker-compose -f docker/docker-compose.yml logs -f
```

### Step 4: Access Application

- **Dashboard**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs
- **Jaeger Traces**: http://localhost:16686

### Stop Services

```bash
docker-compose -f docker/docker-compose.yml down

# To also remove volumes (database data)
docker-compose -f docker/docker-compose.yml down -v
```

## Testing the Application

### Test 1: Health Check

```bash
# Check if backend is running
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database": "ok",
  "timestamp": "2024-06-24T10:30:00"
}
```

### Test 2: Execute a Pipeline

```bash
curl -X POST http://localhost:8000/api/v1/execute-pipeline \
  -H "Content-Type: application/json" \
  -d '{
    "request_name": "Test Pipeline",
    "input_data": {"text": "Hello, World!"},
    "steps": [
      {
        "name": "Validate",
        "type": "processing",
        "config": {}
      }
    ]
  }'
```

### Test 3: List Traces

```bash
curl http://localhost:8000/api/v1/traces?limit=10
```

### Test 4: Run Test Suite

```bash
cd backend
pip install pytest pytest-asyncio

pytest tests/ -v
```

## Running Tests

```bash
cd backend

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_forensics.py -v

# Run with coverage report
pip install pytest-cov
pytest --cov=app tests/
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'app'"

**Solution**: Make sure you're in the `backend` directory when running the backend, or that the backend directory is in your PYTHONPATH.

```bash
cd backend
uvicorn app.main:app --reload
```

### Issue: "Connection refused" when accessing http://localhost:8000

**Solution**: 
1. Check if backend is running: `ps aux | grep uvicorn`
2. Check the port: `lsof -i :8000`
3. Try restarting: Kill the process and run again

### Issue: "OPENAI_API_KEY not found"

**Solution**: 
1. Verify `.env` file exists in the backend directory
2. Check that OPENAI_API_KEY is set correctly (no quotes needed)
3. Restart the backend after updating `.env`

### Issue: Database errors

**Solution for SQLite**:
```bash
# Delete and recreate database
rm forensics.db
# Restart backend - it will auto-create the database
```

**Solution for PostgreSQL**:
```bash
# In Docker:
docker-compose -f docker/docker-compose.yml exec postgres psql -U forensics -d forensics_db

# Then in psql:
DROP DATABASE forensics_db;
CREATE DATABASE forensics_db;
```

### Issue: Streamlit shows "Error: No module named 'streamlit'"

**Solution**: 
```bash
cd frontend
pip install -r requirements.txt
streamlit run streamlit_app.py
```

### Issue: Port already in use

**Solution**: Change the port in the command
```bash
# Backend
uvicorn app.main:app --port 8001

# Frontend
streamlit run streamlit_app.py --server.port=8502
```

## Next Steps

1. **Execute your first pipeline** - Use the API to run a multi-step LLM pipeline
2. **View traces in dashboard** - Check the Streamlit dashboard to see execution traces
3. **Review root cause analysis** - See how failures are analyzed
4. **Export evaluation dataset** - Use failed cases to improve your models
5. **Read the documentation** - Check `README.md` for detailed API reference

## File Structure

```
ai-failure-forensics/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Configuration
│   │   ├── database/            # Database models & CRUD
│   │   ├── api/                 # API routes
│   │   ├── pipeline/            # Pipeline orchestration
│   │   ├── analysis/            # Root cause analysis
│   │   ├── telemetry/           # Tracing setup
│   │   └── utils/               # Utilities
│   ├── requirements.txt
│   └── tests/
├── frontend/
│   ├── streamlit_app.py         # Dashboard
│   └── requirements.txt
├── docker/
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── otel-collector-config.yaml
├── evaluation/                  # Evaluation datasets
├── .env.example                 # Environment template
├── README.md                    # Full documentation
└── GETTING_STARTED.md          # This file
```

## Configuration Tips

### Using PostgreSQL instead of SQLite

Update `.env`:
```
DATABASE_URL=postgresql://forensics:forensics_password@localhost:5432/forensics_db
```

### Using Different OpenAI Model

Update `.env`:
```
OPENAI_MODEL=gpt-4
# or
OPENAI_MODEL=gpt-3.5-turbo
```

### Enabling OpenTelemetry

Update `.env`:
```
OTEL_ENABLED=true
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
```

## Performance Tips

1. **Use PostgreSQL for production** - Better performance and concurrency
2. **Enable connection pooling** - Configured in `app/database/session.py`
3. **Monitor token usage** - Keep track to optimize costs
4. **Archive old traces** - Periodically clean up old data for better performance

## Security Notes

- Never commit `.env` file with real API keys
- Use strong database passwords in production
- Enable HTTPS in production environments
- Use environment variables for all sensitive data
- Regularly rotate API keys

## Getting Help

- Check the main [README.md](README.md) for API documentation
- Review code comments and docstrings
- Check logs: `backend/app.log` or Docker logs
- Run tests to validate your setup: `pytest tests/`

---

Happy monitoring! 🚀
