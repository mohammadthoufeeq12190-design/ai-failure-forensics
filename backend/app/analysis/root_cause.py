from app.database.models import RootCause
from app.database.session import SessionLocal


def analyze_trace(trace_id: str, steps: list):

    # Simple rule-based AI simulation
    category = "unknown"
    explanation = "Unable to determine root cause."
    confidence = 0.5

    for step in steps:
        if step.failure_category:
            category = step.failure_category
            explanation = f"Failure detected in step '{step.step_name}' due to {category}."
            confidence = 0.9
            break

    db = SessionLocal()

    root = RootCause(
        trace_id=trace_id,
        category=category,
        explanation=explanation,
        confidence=confidence
    )

    db.add(root)
    db.commit()
    db.close()

    return {
        "category": category,
        "explanation": explanation,
        "confidence": confidence
    }