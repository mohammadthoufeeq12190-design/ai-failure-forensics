# System Architecture

This document provides a detailed overview of the AI Failure Forensics Tool architecture, components, and data flows.

## Table of Contents

1. [System Overview](#system-overview)
2. [Component Architecture](#component-architecture)
3. [Data Flow](#data-flow)
4. [Technology Stack](#technology-stack)
5. [Database Schema](#database-schema)
6. [API Architecture](#api-architecture)
7. [Deployment Architecture](#deployment-architecture)

## System Overview

The AI Failure Forensics Tool is a comprehensive observability platform designed to monitor, analyze, and improve LLM-based pipelines. It captures every detail of execution, provides intelligent failure analysis, and automatically generates improvement datasets.

### Core Objectives

```
Request with Trace ID
        ↓
   [Pipeline Orchestrator]
        ↓
   Execute Multi-Step Pipeline
        ↓
   Capture Metrics & Telemetry
        ↓
   Detect Failures
        ↓
   AI-Based Root Cause Analysis
        ↓
   Store in Database
        ↓
   Generate Evaluation Dataset
        ↓
   Visualize in Dashboard
```

## Component Architecture

### High-Level Components

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface Layer                      │
│                                                                  │
│  ┌─────────────────────┐           ┌──────────────────────────┐ │
│  │  Streamlit         │           │  OpenAPI/Swagger         │ │
│  │  Dashboard         │◄──────────┤  Documentation           │ │
│  │  - Trace Viewer    │           └──────────────────────────┘ │
│  │  - Analysis View   │                                         │
│  │  - Dataset Export  │                                         │
│  └─────────────────────┘                                         │
└─────────────────────────────────────────────────────────────────┘
                            ↑
                            │
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI Backend Layer                        │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │            Route Handlers & Controllers                  │   │
│  │                                                          │   │
│  │  GET /traces                POST /execute-pipeline      │   │
│  │  GET /traces/{id}           GET /evaluation-datapoints  │   │
│  │  POST /export-dataset       GET /health                 │   │
│  └──────────────────────────────────────────────────────────┘   │
│                            ↑                                     │
│  ┌─────────────────────────┴───────────────────────────────┐   │
│  │        Business Logic & Orchestration Layer             │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                            ↑
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼─────────┐ ┌──────▼──────────┐ ┌──────▼──────────┐
│  Pipeline       │ │  Analysis       │ │  Telemetry     │
│  Orchestration  │ │  Layer          │ │  Layer         │
│                 │ │                 │ │                │
│  - Executor     │ │  - Root Cause   │ │  - Tracing     │
│  - Steps        │ │    Analysis     │ │  - Metrics     │
│  - LLM Provider │ │  - Issue        │ │  - Logging     │
│                 │ │    Categorizer  │ │                │
└──────┬──────────┘ └────────┬────────┘ └────────┬────────┘
       │                     │                   │
       │                     ▼                   │
       │            ┌──────────────────┐         │
       │            │  LangChain       │         │
       │            │  + OpenAI LLM    │         │
       │            └──────────────────┘         │
       │                                         │
       └─────────────────────┬───────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Persistence Layer                            │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  SQLAlchemy ORM                                          │  │
│  │  ┌────────────────────────────────────────────────────┐  │  │
│  │  │  Database Models                                  │  │  │
│  │  │  - RequestTrace                                   │  │  │
│  │  │  - StepTrace                                      │  │  │
│  │  │  - StepFailureAnalysis                            │  │  │
│  │  │  - RootCauseAnalysis                              │  │  │
│  │  │  - EvaluationDatapoint                            │  │  │
│  │  └────────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                             ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Database                                                │  │
│  │  - SQLite (Development)                                  │  │
│  │  - PostgreSQL (Production)                               │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Component Details

#### 1. Pipeline Orchestrator (`app/pipeline/`)

Responsible for managing multi-step LLM pipeline execution.

**Key Classes:**
- `PipelineExecutor`: Executes a sequence of steps
- `PipelineStep`: Abstract base for all steps
- `LLMStep`: Calls an LLM with a prompt
- `ProcessingStep`: Runs custom processing logic
- `LLMProvider`: Interface for LLM backends

**Features:**
- Sequential step execution
- Error handling and recovery
- Token counting and tracking
- Latency measurement
- Input/output validation

#### 2. Analysis Layer (`app/analysis/`)

Provides AI-powered failure analysis.

**Key Classes:**
- `RootCauseAnalyzer`: Analyzes failures using LLM
- Categorizes issues into predefined types
- Generates recommended actions

**Capabilities:**
- Step-level failure analysis
- Trace-level root cause identification
- Issue categorization
- Confidence scoring

#### 3. Telemetry Layer (`app/telemetry/`)

Manages tracing and observability.

**Components:**
- OpenTelemetry SDK initialization
- Span creation and management
- Automatic instrumentation of:
  - FastAPI routes
  - Database queries
  - HTTP requests
- Jaeger exporter configuration

**Features:**
- Distributed tracing
- Performance metrics
- Error tracking
- Span context propagation

#### 4. Database Layer (`app/database/`)

Handles persistent storage of all forensics data.

**Components:**
- `models.py`: SQLAlchemy ORM models
- `session.py`: Database connection management
- `crud.py`: CRUD operations

**Supported Databases:**
- SQLite (default, development)
- PostgreSQL (production)

#### 5. API Layer (`app/api/`)

RESTful API endpoints.

**Routes:**
- Health check
- Pipeline execution
- Trace retrieval
- Evaluation dataset export

## Data Flow

### Request Processing Flow

```
1. Client Request
   {
     "request_name": "string",
     "input_data": {...},
     "steps": [...]
   }
   ↓
2. Create Request Trace
   - Generate unique trace_id
   - Store in database with status="pending"
   ↓
3. Initialize Tracer Context
   - Set OTEL context with trace_id
   ↓
4. Execute Pipeline Steps
   For each step:
     a) Create step trace record
     b) Record start time
     c) Execute step (LLM, processing, etc.)
     d) Measure latency
     e) Count tokens
     f) Record output/errors
     g) Update step trace record
   ↓
5. Failure Detection
   If any step failed:
     a) Mark trace as "failed"
     b) Identify failing step
     c) Extract error details
   ↓
6. AI-Based Analysis (if failed)
   a) Analyze step failure using LLM
   b) Categorize issue
   c) Generate recommended fixes
   d) Create RootCauseAnalysis record
   ↓
7. Evaluation Dataset Generation
   For each failed step:
     a) Extract input/output/error
     b) Create EvaluationDatapoint
     c) Mark for export
   ↓
8. Update Trace Status
   - Mark as "success" or "failed"
   - Record total latency
   - Record total tokens
   - Set completion timestamp
   ↓
9. Return Response
   {
     "trace_id": "...",
     "status": "success|failed",
     "steps": [...],
     "root_cause_analysis": {...}
   }
```

### Database Write Flow

```
Pipeline Execution
        ↓
Multiple INSERT/UPDATE operations
        ↓
┌──────────────────────────┐
│  RequestTrace            │ ← Create + Update on completion
└──────────────────────────┘
        ↓
┌──────────────────────────┐
│  StepTrace (per step)    │ ← Create + Update after execution
└──────────────────────────┘
        ↓
    [If failed]
        ↓
┌──────────────────────────┐
│  StepFailureAnalysis     │ ← Create with AI analysis
└──────────────────────────┘
        ↓
┌──────────────────────────┐
│  RootCauseAnalysis       │ ← Create for failed trace
└──────────────────────────┘
        ↓
┌──────────────────────────┐
│  EvaluationDatapoint     │ ← Create from failed step
└──────────────────────────┘
```

### Query Flow (Dashboard)

```
User Views Dashboard
        ↓
Streamlit Fetches Data via API
        ↓
┌─────────────────────┐
│  List Traces        │ ← GET /traces?limit=50
│  (recent failures)  │
└─────────────────────┘
        ↓
┌─────────────────────┐
│  Get Trace Details  │ ← GET /traces/{trace_id}
│  (with RCA)         │
└─────────────────────┘
        ↓
┌─────────────────────┐
│  List Datapoints    │ ← GET /evaluation-datapoints
│  (for export)       │
└─────────────────────┘
        ↓
Render Visualizations
```

## Technology Stack

### Backend

| Layer | Technology | Purpose |
|-------|------------|---------|
| Web Framework | FastAPI | HTTP API, async support |
| ORM | SQLAlchemy | Database abstraction |
| LLM Integration | LangChain | LLM orchestration |
| LLM API | OpenAI | Language model inference |
| Tracing | OpenTelemetry | Distributed tracing |
| Async | asyncio | Asynchronous execution |

### Database

| Type | Technology | Use |
|------|-----------|-----|
| Primary | SQLite/PostgreSQL | Trace storage |
| Cache | In-memory | Session state |

### Frontend

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Framework | Streamlit | Dashboard UI |
| Charting | Plotly | Interactive visualizations |
| Data Processing | Pandas | Data manipulation |

### Infrastructure

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Containerization | Docker | Application packaging |
| Orchestration | Docker Compose | Multi-service management |
| Tracing Backend | Jaeger | Trace visualization |
| OTEL Collector | OpenTelemetry Collector | Trace collection |

## Database Schema

### Entity Relationship Diagram

```
RequestTrace
├── trace_id (PK)
├── request_name
├── user_id
├── status
├── total_latency_ms
├── total_tokens_used
├── created_at
├── updated_at
└── [Relations]
    ├── 1 → * StepTrace
    ├── 1 → 1 RootCauseAnalysis
    └── 1 → * EvaluationDatapoint

StepTrace
├── id (PK)
├── trace_id (FK)
├── step_name
├── step_index
├── status
├── latency_ms
├── input_tokens
├── output_tokens
├── created_at
└── [Relations]
    ├── * → 1 RequestTrace
    └── 1 → 1 StepFailureAnalysis

StepFailureAnalysis
├── id (PK)
├── step_id (FK, unique)
├── issue_category
├── severity
├── detailed_error
├── suggested_fix
├── confidence_score
└── [Relations]
    └── * → 1 StepTrace

RootCauseAnalysis
├── id (PK)
├── trace_id (FK, unique)
├── primary_issue
├── contributing_factors (JSON)
├── root_cause_description
├── recommended_actions (JSON)
├── priority
└── [Relations]
    └── * → 1 RequestTrace

EvaluationDatapoint
├── id (PK)
├── trace_id (FK, optional)
├── step_name
├── issue_category
├── input_data (JSON)
├── expected_output (JSON)
├── actual_output (JSON)
├── error_description
├── suggested_improvement
├── difficulty_level
├── created_at
└── exported
```

## API Architecture

### REST Endpoint Design

```
/api/v1
├── /health
│   └── GET: System health check
│
├── /execute-pipeline
│   └── POST: Execute multi-step pipeline
│
├── /traces
│   ├── GET: List traces (paginated)
│   └── /{trace_id}
│       └── GET: Detailed trace with analysis
│
├── /evaluation-datapoints
│   ├── GET: List datapoints (paginated)
│   └── /export
│       └── POST: Export dataset (JSONL/CSV)
```

### Request/Response Flow

```
POST /api/v1/execute-pipeline
Request Body:
{
  "request_name": "string",
  "user_id": "string?",
  "input_data": {...},
  "steps": [
    {
      "name": "string",
      "type": "llm|processing|validation",
      "config": {...}
    }
  ]
}
    ↓
[Processing]
    ↓
Response:
{
  "trace_id": "uuid",
  "request_name": "string",
  "status": "success|failed",
  "total_latency_ms": number,
  "total_tokens_used": number,
  "steps": [
    {
      "step_index": number,
      "step_name": "string",
      "status": "success|failed",
      "latency_ms": number,
      "tokens": number,
      "error": "string?"
    }
  ],
  "final_output": {...}?
}
```

## Deployment Architecture

### Docker Compose Setup

```
┌──────────────────────────────────────┐
│         Docker Network               │
│                                      │
│ ┌────────────────┐                   │
│ │  Streamlit     │                   │
│ │  Port: 8501    │                   │
│ └────────┬───────┘                   │
│          │                           │
│ ┌────────▼───────────────────────┐   │
│ │  FastAPI Backend               │   │
│ │  Port: 8000                    │   │
│ ├────────────────────────────────┤   │
│ │  SQLAlchemy ORM                │   │
│ └────────┬───────────────────────┘   │
│          │                           │
│ ┌────────▼───────────────────────┐   │
│ │  PostgreSQL                    │   │
│ │  Port: 5432                    │   │
│ └────────────────────────────────┘   │
│                                      │
│ ┌────────────────────────────────┐   │
│ │  OpenTelemetry Collector       │   │
│ │  Port: 4317/4318              │   │
│ ├────────────────────────────────┤   │
│ │  Jaeger (Trace Storage)        │   │
│ │  Port: 16686                   │   │
│ └────────────────────────────────┘   │
└──────────────────────────────────────┘
```

### Production Deployment (Kubernetes)

```
Namespace: forensics

Services:
├── backend-service (ClusterIP:8000)
├── frontend-service (LoadBalancer:8501)
├── postgres-service (ClusterIP:5432)
├── otel-collector-service (ClusterIP:4317)
└── jaeger-service (ClusterIP:16686)

Deployments:
├── backend (replicas: 3)
├── frontend (replicas: 2)
├── postgres (stateful: 1)
├── otel-collector (replicas: 1)
└── jaeger (replicas: 1)

ConfigMaps:
├── backend-config
├── otel-config
└── jaeger-config

Secrets:
├── openai-key
├── db-credentials
└── api-keys
```

## Scalability Considerations

### Horizontal Scaling

- **Backend**: Stateless FastAPI servers (scale via replicas)
- **Frontend**: Stateless Streamlit apps (scale via load balancer)
- **Database**: PostgreSQL with read replicas for analytics

### Caching Strategy

```
├── HTTP Response Caching (Cache-Control headers)
├── Database Query Caching (Redis)
└── API Response Caching (with TTL)
```

### Performance Optimization

1. **Database Indexing**
   - trace_id (fast lookup)
   - status (filtering)
   - created_at (time-based queries)

2. **Query Optimization**
   - Use pagination for large result sets
   - Eager loading of relationships
   - Database connection pooling

3. **Async Processing**
   - Async LLM API calls
   - Background analysis tasks
   - Batch datapoint exports

## Security Architecture

```
External Request
    ↓
[API Gateway / Load Balancer]
    ↓
[Authentication Middleware]
    ↓
[Authorization Checks]
    ↓
[Input Validation]
    ↓
[Rate Limiting]
    ↓
FastAPI Application
    ↓
[Database Constraints]
    ↓
PostgreSQL / SQLite
```

---

For implementation details, see the individual module documentation and code comments.
