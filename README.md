# 🔬 AI Failure Forensics Tool

A comprehensive, production-grade observability platform for monitoring, analyzing, and improving multi-step LLM pipelines. This tool provides real-time tracing, intelligent failure analysis, root cause identification, and automatic evaluation dataset generation from failed cases.

## 📋 Overview

The AI Failure Forensics Tool is designed to help AI engineers build reliable, debuggable, and continuously improving LLM-based systems. It captures every detail of pipeline execution, uses AI-powered analysis to identify root causes, and automatically builds evaluation datasets to improve model performance.

### Key Features

- **🔍 Trace ID Management**: Unique trace ID for every request, enabling end-to-end tracing
- **📊 Comprehensive Logging**: Captures inputs, outputs, prompts, latency, token usage, and errors at each step
- **🎯 Failure Detection**: Automatic detection and classification of pipeline failures
- **🧠 AI-Based Root Cause Analysis**: Uses LLM to analyze and explain why failures occurred
- **📈 Smart Issue Categorization**: Classifies issues (prompt errors, hallucinations, extraction failures, misclassification)
- **💾 Database Storage**: SQLite or PostgreSQL for reliable trace persistence
- **📉 Interactive Dashboard**: Streamlit-based visualization with step-by-step debugging
- **🔗 OpenTelemetry Integration**: Production-grade tracing with optional Jaeger visualization
- **📚 Evaluation Dataset Generation**: Automatic creation of fine-tuning datasets from failed cases
- **⚡ Token Tracking**: Monitor and optimize token usage across pipeline stages

## 🏗️ Architecture
<p align="center">
  <img src="assets/ai-failure-diagrams.png" width="100%">
</p>
```
┌─────────────────────────────────────────────────────────────┐
│                    Client Application                        │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
    ┌───▼────────┐        ┌──────▼────────┐
    │ FastAPI    │        │ Streamlit     │
    │ Backend    │        │ Dashboard     │
    │ (Port 8000)│        │ (Port 8501)   │
    └───┬────────┘        └───────────────┘
        │
    ┌───┴──────────────────────────────────┐
    │    Pipeline Orchestration Layer       │
    │ - LLMStep                             │
    │ - ProcessingStep                      │
    │ - ValidationStep                      │
    └───┬──────────────────────────────────┘
        │
    ┌───┴────────────────────────────────────┐
    │      Tracing & Instrumentation        │
    │ - OpenTelemetry                        │
    │ - Trace Context Management            │
    │ - Token Counter                        │
    └───┬────────────────────────────────────┘
        │
    ┌───┴────────────────────────────────────┐
    │    Analysis & Forensics Layer          │
    │ - Root Cause Analysis (LLM-powered)    │
    │ - Issue Categorization                 │
    │ - Failure Pattern Detection            │
    └───┬────────────────────────────────────┘
        │
    ┌───┴────────────────────────────────────┐
    │       Persistence Layer                │
    │ - SQLite / PostgreSQL                  │
    │ - Request Traces                       │
    │ - Step Traces                          │
    │ - Failure Analysis                     │
    │ - Evaluation Datapoints                │
    └────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional)
- OpenAI API key
- PostgreSQL or SQLite (default)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ai-failure-forensics
```

2. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

3. **Install dependencies**
```bash
cd backend
pip install -r requirements.txt
```

4. **Initialize database**
```bash
python -m alembic upgrade head  # If using Alembic
# Or simply run the app - it auto-creates tables
```

### Running Locally

**Option 1: Direct Python (Development)**

```bash
# Backend
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# In another terminal - Frontend
cd frontend
streamlit run streamlit_app.py
```

**Option 2: Docker Compose (Production-like)**

```bash
docker-compose -f docker/docker-compose.yml up -d
```

Access the dashboard at: `http://localhost:8501`

## 📚 Usage

### 1. Execute a Pipeline

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/execute-pipeline",
    json={
        "request_name": "Content Classification",
        "user_id": "user_123",
        "input_data": {"content": "Sample text to classify"},
        "steps": [
            {
                "name": "Validate Input",
                "type": "processing",
                "config": {"validate": True}
            },
            {
                "name": "Classify Content",
                "type": "llm",
                "config": {
                    "prompt": "Classify the following content: {content}",
                    "model": "gpt-4-turbo-preview"
                }
            },
            {
                "name": "Extract Results",
                "type": "processing",
                "config": {"parse_json": True}
            }
        ]
    }
)

trace_id = response.json()["trace_id"]
print(f"Pipeline executed with trace ID: {trace_id}")
```

### 2. View Trace Details

```python
response = requests.get(
    f"http://localhost:8000/api/v1/traces/{trace_id}"
)

trace = response.json()
print(f"Status: {trace['status']}")
print(f"Total Latency: {trace['total_latency_ms']}ms")
print(f"Tokens Used: {trace['total_tokens_used']}")

# If failed, view root cause analysis
if trace.get("root_cause_analysis"):
    rca = trace["root_cause_analysis"]
    print(f"Primary Issue: {rca['primary_issue']}")
    print(f"Recommended Actions: {rca['recommended_actions']}")
```

### 3. Export Evaluation Dataset

```python
response = requests.post(
    "http://localhost:8000/api/v1/evaluation-datapoints/export",
    json={"format": "jsonl"}
)

with open("evaluation_dataset.jsonl", "w") as f:
    f.write(response.json()["content"])
```

## 📊 API Reference

### Endpoints

#### Health Check
```
GET /api/v1/health
```
Returns system health status and database connectivity.

#### Execute Pipeline
```
POST /api/v1/execute-pipeline
Content-Type: application/json

{
  "request_name": "string",
  "user_id": "string (optional)",
  "input_data": {...},
  "steps": [
    {
      "name": "string",
      "type": "llm|processing|validation|classification",
      "config": {...}
    }
  ]
}
```

#### Get Trace Details
```
GET /api/v1/traces/{trace_id}
```
Returns complete trace information including steps and root cause analysis.

#### List Traces
```
GET /api/v1/traces?limit=100&offset=0&status=success|failed
```
Lists traces with pagination and filtering.

#### Get Evaluation Datapoints
```
GET /api/v1/evaluation-datapoints?limit=100&offset=0&exported=false
```
Lists evaluation datapoints from failed cases.

#### Export Evaluation Dataset
```
POST /api/v1/evaluation-datapoints/export
Content-Type: application/json

{
  "format": "jsonl|csv"
}
```

## 🗄️ Database Schema

### Tables

**request_traces**: Main request execution records
- `trace_id`: Unique identifier
- `request_name`: Name of the request
- `user_id`: User who made the request
- `status`: pending, success, failed
- `total_latency_ms`: Total execution time
- `total_tokens_used`: Sum of all tokens
- `input_data`: Request input
- `output_data`: Final output

**step_traces**: Individual step execution records
- `step_id`: Unique step identifier
- `trace_id`: Reference to parent trace
- `step_name`: Name of the step
- `status`: Success or failure
- `latency_ms`: Step execution time
- `input_tokens`: Tokens consumed for input
- `output_tokens`: Tokens in output
- `error_message`: Error description if failed

**step_failures**: Detailed failure analysis
- `failure_id`: Unique identifier
- `step_id`: Reference to step
- `issue_category`: Type of issue
- `severity`: low, medium, high, critical
- `detailed_error`: Analysis details
- `suggested_fix`: Recommended fix
- `confidence_score`: Confidence in analysis (0-1)

**root_cause_analysis**: Trace-level analysis
- `trace_id`: Reference to trace
- `primary_issue`: Main cause
- `contributing_factors`: List of contributing issues
- `root_cause_description`: Detailed explanation
- `recommended_actions`: List of recommended fixes
- `priority`: low, medium, high

**evaluation_datapoints**: Training data from failures
- `step_name`: Failed step
- `issue_category`: Type of failure
- `input_data`: Step input
- `expected_output`: What should have happened
- `actual_output`: What actually happened
- `error_description`: Failure description
- `suggested_improvement`: How to fix

## 🔬 Issue Categories

The tool automatically categorizes failures:

- **prompt_error**: Issues with prompt formatting or template
- **hallucination**: LLM generated false/made-up information
- **extraction_failure**: Failed to extract structured data
- **misclassification**: Incorrect classification result
- **timeout**: Pipeline step exceeded timeout
- **token_limit_exceeded**: Exceeded token limits
- **invalid_input**: Invalid input data
- **external_api_error**: Third-party API failure
- **unknown**: Unable to categorize

## 📈 Dashboard Features

### Traces Overview
- Summary metrics (success rate, failure count)
- Status distribution chart
- Latency distribution
- Token usage trends

### Trace Debugging
- Step-by-step execution flow
- Error details for failed steps
- Root cause analysis visualization
- Token breakdown by step

### Evaluation Dataset
- Failed case inventory
- Issue category distribution
- Dataset statistics
- Export functionality

### Reports
- Failure summary reports
- Performance analysis
- Token usage reports
- Trend analysis

## 🔧 Configuration

### Environment Variables

```bash
# Application
APP_NAME=AI Failure Forensics Tool
DEBUG=false

# Database (choose one)
DATABASE_URL=sqlite:///./forensics.db  # SQLite
# DATABASE_URL=postgresql://user:pass@localhost/db  # PostgreSQL

# OpenAI
OPENAI_API_KEY=sk-your-key
OPENAI_MODEL=gpt-4-turbo-preview

# Tracing
OTEL_ENABLED=true
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317

# Pipeline
PIPELINE_TIMEOUT_SECONDS=300
MAX_TOKENS_PER_REQUEST=4096
TOKEN_WARNING_THRESHOLD=0.8

# Logging
LOG_LEVEL=INFO
```

## 🧪 Testing

Run the test suite:

```bash
cd backend
pytest tests/ -v
pytest tests/ -v --cov=app  # With coverage
```

Test coverage includes:
- Database models and CRUD operations
- API endpoints
- Pipeline orchestration
- Root cause analysis
- Token counting

## 📦 Deployment

### Docker Compose (Recommended)

```bash
docker-compose -f docker/docker-compose.yml up -d
```

Services:
- **backend**: FastAPI application (port 8000)
- **frontend**: Streamlit dashboard (port 8501)
- **postgres**: PostgreSQL database (port 5432)
- **otel-collector**: OpenTelemetry collector (port 4317)
- **jaeger**: Trace visualization (port 16686)

### Kubernetes (Production)

Create deployment manifests in `k8s/` directory:

```bash
kubectl apply -f k8s/
kubectl port-forward svc/forensics-backend 8000:8000
kubectl port-forward svc/forensics-frontend 8501:8501
```

## 📊 Monitoring

### OpenTelemetry Integration

The tool automatically instruments:
- FastAPI requests
- Database queries (SQLAlchemy)
- HTTP calls (requests library)
- Custom pipeline steps

View traces in Jaeger at: `http://localhost:16686`

### Metrics

Prometheus metrics are exposed at:
- `http://localhost:8888/metrics` (collector)
- `http://localhost:9090` (Prometheus, if configured)

## 🎯 Best Practices

1. **Always use tracing**: Every request gets a unique trace ID for debugging

2. **Monitor token usage**: Keep track of token consumption to optimize costs

3. **Set appropriate timeouts**: Configure pipeline timeouts based on your SLAs

4. **Regular evaluation dataset export**: Use failed cases to create fine-tuning datasets

5. **Review root cause analysis**: Use AI-generated insights to improve prompts

6. **Enable OpenTelemetry**: Set up proper tracing for production systems

7. **Database maintenance**: Periodically archive old traces and datapoints

## 🏆 Portfolio Value

This project demonstrates:

✅ **AI Pipeline Observability**
- Full instrumentation of multi-step workflows
- Real-time monitoring and alerting capabilities

✅ **LLM Debugging**
- Step-level execution tracing
- Failure detection and analysis

✅ **Root Cause Analysis**
- AI-powered failure analysis
- Intelligent issue categorization

✅ **Evaluation Dataset Generation**
- Automatic dataset creation from failures
- Systematic improvement pipeline

✅ **Full-Stack AI System Design**
- Backend: FastAPI, SQLAlchemy, LangChain
- Frontend: Streamlit with rich visualizations
- Infrastructure: Docker, OpenTelemetry, PostgreSQL

✅ **Production-Grade Implementation**
- Comprehensive error handling
- Database persistence
- API design best practices
- Full test coverage

## 🚦 Roadmap

- [ ] Real-time alerting (Slack, email)
- [ ] Performance anomaly detection
- [ ] A/B testing framework
- [ ] Model version tracking
- [ ] Automated prompt optimization
- [ ] Multi-tenant support
- [ ] GraphQL API
- [ ] Mobile dashboard
- [ ] Advanced analytics

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## 📧 Support

For issues, questions, or suggestions:
- GitHub Issues: [project-issues]
- Email: support@forensics.ai
- Documentation: [docs-link]

---

**Built with ❤️ for AI Engineers**

*Monitor. Analyze. Improve. Repeat.*
