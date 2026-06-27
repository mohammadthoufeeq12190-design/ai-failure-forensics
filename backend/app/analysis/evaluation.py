import json
from app.database.session import SessionLocal
from app.database.models import Trace, Step


def generate_evaluation_dataset(output_file="evaluation_dataset.jsonl"):
    db = SessionLocal()

    failed_traces = db.query(Trace).filter(Trace.status == "failed").all()

    dataset = []

    for trace in failed_traces:
        steps = db.query(Step).filter(Step.trace_id == trace.id).all()

        input_data = None
        failure_category = None
        error_message = None

        for step in steps:
            if step.step_name == "input_processing":
                input_data = step.input_data
            if step.status == "failed":
                failure_category = step.failure_category
                error_message = step.error

        dataset.append({
            "trace_id": trace.id,
            "input": input_data,
            "failure_category": failure_category,
            "error": error_message
        })

    db.close()

    with open(output_file, "w") as f:
        for item in dataset:
            f.write(json.dumps(item) + "\n")

    return {
        "message": "Evaluation dataset generated",
        "total_failed_cases": len(dataset),
        "file": output_file
    }