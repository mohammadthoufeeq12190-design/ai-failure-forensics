from fastapi import FastAPI
from app.api.routes import router
from app.database.session import engine
from app.database import models

# Create tables automatically
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Failure Forensics Tool")

app.include_router(router)


@app.get("/")
def health_check():
    return {"status": "running"}