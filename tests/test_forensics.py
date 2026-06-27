"""Test suite for AI Failure Forensics."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from app.main import app
from app.database.models import Base, IssueCategory
from app.database import crud


# ============================================================================
# Fixtures
# ============================================================================

@pytest.fixture(scope="function")
def test_db():
    """Create a test database."""
    # Use in-memory SQLite for testing
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = SessionLocal()
    yield db
    db.close()


@pytest.fixture
def client(test_db):
    """Create a test client."""
    def override_get_db():
        yield test_db
    
    app.dependency_overrides[crud.get_db] = override_get_db
    
    client = TestClient(app)
    yield client
    
    app.dependency_overrides.clear()


# ============================================================================
# Database Tests
# ============================================================================

class TestDatabaseModels:
    """Test database models and CRUD operations."""
    
    def test_create_request_trace(self, test_db):
        """Test creating a request trace."""
        trace = crud.create_request_trace(
            test_db,
            request_name="Test Request",
            user_id="user_123",
            input_data={"key": "value"}
        )
        
        assert trace.trace_id is not None
        assert trace.request_name == "Test Request"
        assert trace.user_id == "user_123"
        assert trace.status == "pending"
    
    def test_get_request_trace(self, test_db):
        """Test retrieving a request trace."""
        # Create trace
        created_trace = crud.create_request_trace(
            test_db,
            request_name="Test Request"
        )
        
        # Retrieve trace
        retrieved_trace = crud.get_request_trace(test_db, created_trace.trace_id)
        
        assert retrieved_trace is not None
        assert retrieved_trace.trace_id == created_trace.trace_id
        assert retrieved_trace.request_name == "Test Request"
    
    def test_update_request_trace(self, test_db):
        """Test updating a request trace."""
        # Create trace
        trace = crud.create_request_trace(test_db, request_name="Test Request")
        
        # Update trace
        updated_trace = crud.update_request_trace(
            test_db,
            trace_id=trace.trace_id,
            status="success",
            total_tokens_used=150,
            total_latency_ms=1500.0
        )
        
        assert updated_trace.status == "success"
        assert updated_trace.total_tokens_used == 150
        assert updated_trace.total_latency_ms == 1500.0
    
    def test_create_step_trace(self, test_db):
        """Test creating a step trace."""
        # Create parent trace
        parent_trace = crud.create_request_trace(test_db, request_name="Test")
        
        # Create step
        step = crud.create_step_trace(
            test_db,
            trace_id=parent_trace.trace_id,
            step_name="Processing",
            step_index=0,
            input_data={"input": "data"}
        )
        
        assert step.trace_id == parent_trace.trace_id
        assert step.step_name == "Processing"
        assert step.step_index == 0
    
    def test_create_failure_analysis(self, test_db):
        """Test creating failure analysis."""
        # Create parent trace and step
        parent_trace = crud.create_request_trace(test_db, request_name="Test")
        step = crud.create_step_trace(
            test_db,
            trace_id=parent_trace.trace_id,
            step_name="Processing",
            step_index=0
        )
        
        # Create failure analysis
        analysis = crud.create_failure_analysis(
            test_db,
            step_id=step.id,
            issue_category="prompt_error",
            severity="high",
            detailed_error="Invalid prompt format",
            suggested_fix="Check prompt template",
            confidence_score=0.95
        )
        
        assert analysis.issue_category == IssueCategory.PROMPT_ERROR
        assert analysis.severity == "high"
        assert analysis.confidence_score == 0.95
    
    def test_create_root_cause_analysis(self, test_db):
        """Test creating root cause analysis."""
        # Create trace
        trace = crud.create_request_trace(test_db, request_name="Test")
        
        # Create RCA
        rca = crud.create_root_cause_analysis(
            test_db,
            trace_id=trace.trace_id,
            primary_issue="Invalid input data",
            contributing_factors=["Missing field", "Type mismatch"],
            root_cause_description="Input validation failed",
            recommended_actions=["Validate input", "Check schema"],
            priority="high"
        )
        
        assert rca.primary_issue == "Invalid input data"
        assert len(rca.contributing_factors) == 2
        assert rca.priority == "high"
    
    def test_create_evaluation_datapoint(self, test_db):
        """Test creating evaluation datapoint."""
        datapoint = crud.create_evaluation_datapoint(
            test_db,
            step_name="Classification",
            issue_category="misclassification",
            input_data={"text": "sample"},
            expected_output={"class": "A"},
            actual_output={"class": "B"},
            error_description="Wrong classification",
            difficulty_level="hard"
        )
        
        assert datapoint.step_name == "Classification"
        assert datapoint.issue_category == IssueCategory.MISCLASSIFICATION
        assert not datapoint.exported
    
    def test_get_failed_traces(self, test_db):
        """Test retrieving failed traces."""
        # Create successful trace
        trace1 = crud.create_request_trace(test_db, request_name="Success")
        crud.update_request_trace(test_db, trace1.trace_id, status="success")
        
        # Create failed traces
        trace2 = crud.create_request_trace(test_db, request_name="Failed 1")
        crud.update_request_trace(test_db, trace2.trace_id, status="failed")
        
        trace3 = crud.create_request_trace(test_db, request_name="Failed 2")
        crud.update_request_trace(test_db, trace3.trace_id, status="failed")
        
        # Retrieve failed traces
        failed_traces = crud.get_failed_traces(test_db)
        
        assert len(failed_traces) == 2
        assert all(t.status == "failed" for t in failed_traces)


# ============================================================================
# API Tests
# ============================================================================

class TestAPI:
    """Test API endpoints."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "database" in data
    
    def test_list_traces_empty(self, client):
        """Test listing traces when empty."""
        response = client.get("/api/v1/traces")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_export_evaluation_dataset(self, client, test_db):
        """Test exporting evaluation dataset."""
        # Create some evaluation datapoints
        crud.create_evaluation_datapoint(
            test_db,
            step_name="Test",
            issue_category="prompt_error",
            input_data={"test": "data"}
        )
        
        response = client.post(
            "/api/v1/evaluation-datapoints/export",
            json={"format": "jsonl"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["format"] == "jsonl"
        assert data["count"] >= 0


# ============================================================================
# Analysis Tests
# ============================================================================

class TestAnalysis:
    """Test root cause analysis functionality."""
    
    def test_categorize_issue(self):
        """Test issue categorization."""
        from app.analysis import get_analyzer
        
        analyzer = get_analyzer()
        
        # Test various error messages
        assert analyzer.categorize_issue("Prompt template error") == IssueCategory.PROMPT_ERROR
        assert analyzer.categorize_issue("Request timed out") == IssueCategory.TIMEOUT
        assert analyzer.categorize_issue("Token limit exceeded") == IssueCategory.TOKEN_LIMIT_EXCEEDED
        assert analyzer.categorize_issue("Failed to extract JSON") == IssueCategory.EXTRACTION_FAILURE


# ============================================================================
# Pipeline Tests
# ============================================================================

class TestPipeline:
    """Test pipeline orchestration."""
    
    def test_pipeline_executor_creation(self):
        """Test creating a pipeline executor."""
        from app.pipeline import create_executor
        
        executor = create_executor("trace_123", "test_request")
        
        assert executor.trace_id == "trace_123"
        assert executor.request_name == "test_request"
        assert len(executor.steps) == 0


# ============================================================================
# Token Counter Tests
# ============================================================================

class TestTokenCounter:
    """Test token counting functionality."""
    
    def test_count_tokens(self):
        """Test basic token counting."""
        from app.utils import count_text_tokens
        
        text = "This is a test sentence."
        tokens = count_text_tokens(text)
        
        assert tokens > 0
        assert tokens < len(text)  # Should be less than char count
    
    def test_count_empty_text(self):
        """Test counting tokens in empty text."""
        from app.utils import count_text_tokens
        
        tokens = count_text_tokens("")
        assert tokens == 0


# ============================================================================
# Run Tests
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
