from sqlalchemy import Column, String, Float, DateTime, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base


# ====================================================
# TRACE TABLE
# ====================================================
class Trace(Base):
    __tablename__ = "traces"

    id = Column(String, primary_key=True, index=True)
    status = Column(String)
    total_latency = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    steps = relationship("Step", back_populates="trace")


# ====================================================
# STEP TABLE
# ====================================================
class Step(Base):
    __tablename__ = "steps"

    id = Column(Integer, primary_key=True, index=True)
    trace_id = Column(String, ForeignKey("traces.id"))

    step_name = Column(String)
    input_data = Column(Text)
    output_data = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    latency = Column(Float)
    status = Column(String)
    failure_category = Column(String, nullable=True)

    trace = relationship("Trace", back_populates="steps")


# ====================================================
# ROOT CAUSE TABLE
# ====================================================
class RootCause(Base):
    __tablename__ = "root_causes"

    id = Column(Integer, primary_key=True, index=True)
    trace_id = Column(String)
    category = Column(String)
    explanation = Column(Text)
    confidence = Column(Float)