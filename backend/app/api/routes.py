from fastapi import APIRouter
import uuid
import time
import json

from app.database.session import SessionLocal
from app.database.models import Trace, Step
from app.analysis.root_cause import analyze_trace
from app.analysis.evaluation import generate_evaluation_dataset

router = APIRouter()


# ====================================================
# FAILURE CLASSIFIER
# ====================================================
def classify_failure(error_message: str) -> str:
    error_message = error_message.lower()

    if "missing" in error_message:
        return "validation_error"
    elif "hallucination" in error_message:
        return "hallucination"
    elif "timeout" in error_message:
        return "timeout"
    else:
        return "unknown_error"


# ====================================================
# RUN PIPELINE
# ====================================================
@router.post("/run")
async def run_pipeline(payload: dict):
    trace_id = str(uuid.uuid4())
    db = SessionLocal()
    overall_start = time.time()

    trace = Trace(
        id=trace_id,
        status="running",
        total_latency=0
    )
    db.add(trace)
    db.commit()

    try:
        # STEP 1
        step1_start = time.time()
        time.sleep(0.3)

        message = payload.get("message")
        if not message:
            raise ValueError("Missing 'message' field")

        step1_output = {"processed_input": message}
        step1_latency = time.time() - step1_start

        db.add(Step(
            trace_id=trace_id,
            step_name="input_processing",
            input_data=json.dumps(payload),
            output_data=json.dumps(step1_output),
            latency=step1_latency,
            status="success"
        ))
        db.commit()

        # STEP 2
        step2_start = time.time()
        time.sleep(0.3)

        if message.lower() == "fail":
            raise RuntimeError("Simulated LLM hallucination")

        step2_output = {"result": "LLM response simulation"}
        step2_latency = time.time() - step2_start

        db.add(Step(
            trace_id=trace_id,
            step_name="llm_call",
            input_data=json.dumps(step1_output),
            output_data=json.dumps(step2_output),
            latency=step2_latency,
            status="success"
        ))
        db.commit()

        total_latency = time.time() - overall_start
        trace.status = "success"
        trace.total_latency = total_latency
        db.commit()
        db.close()

        return {
            "trace_id": trace_id,
            "status": "success",
            "total_latency": total_latency
        }

    except Exception as e:
        failure_type = classify_failure(str(e))

        db.add(Step(
            trace_id=trace_id,
            step_name="failure",
            input_data=json.dumps(payload),
            output_data=None,
            error=str(e),
            latency=0,
            status="failed",
            failure_category=failure_type
        ))

        trace.status = "failed"
        db.commit()
        db.close()

        return {
            "trace_id": trace_id,
            "status": "failed",
            "error": str(e),
            "failure_category": failure_type
        }


# ====================================================
# TRACE RETRIEVAL
# ====================================================
@router.get("/trace/{trace_id}")
def get_trace(trace_id: str):
    db = SessionLocal()

    trace = db.query(Trace).filter(Trace.id == trace_id).first()
    if not trace:
        db.close()
        return {"error": "Trace not found"}

    steps = db.query(Step).filter(Step.trace_id == trace_id).all()

    result = {
        "trace_id": trace.id,
        "status": trace.status,
        "total_latency": trace.total_latency,
        "created_at": trace.created_at,
        "steps": []
    }

    for step in steps:
        result["steps"].append({
            "step_name": step.step_name,
            "status": step.status,
            "latency": step.latency,
            "input": step.input_data,
            "output": step.output_data,
            "error": step.error,
            "failure_category": step.failure_category
        })

    db.close()
    return result


# ====================================================
# TRACE LIST
# ====================================================
@router.get("/trace-list")
def list_traces():
    db = SessionLocal()
    traces = db.query(Trace).all()

    result = []
    for trace in traces:
        result.append({
            "trace_id": trace.id,
            "status": trace.status,
            "created_at": trace.created_at
        })

    db.close()
    return result


# ====================================================
# ANALYTICS
# ====================================================
@router.get("/analytics")
def get_analytics():
    db = SessionLocal()

    traces = db.query(Trace).all()
    total = len(traces)
    failed = len([t for t in traces if t.status == "failed"])

    failure_rate = (failed / total * 100) if total > 0 else 0

    db.close()

    return {
        "total_traces": total,
        "failed_traces": failed,
        "failure_rate_percent": round(failure_rate, 2)
    }


# ====================================================
# AI ROOT CAUSE ANALYSIS
# ====================================================
@router.post("/analyze/{trace_id}")
def analyze_failure(trace_id: str):
    db = SessionLocal()

    trace = db.query(Trace).filter(Trace.id == trace_id).first()
    if not trace:
        db.close()
        return {"error": "Trace not found"}

    if trace.status != "failed":
        db.close()
        return {"message": "Trace did not fail"}

    steps = db.query(Step).filter(Step.trace_id == trace_id).all()
    result = analyze_trace(trace_id, steps)

    db.close()
    return result


# ====================================================
# EVALUATION DATASET GENERATION
# ====================================================
@router.post("/generate-eval-dataset")
def generate_dataset():
    return generate_evaluation_dataset()