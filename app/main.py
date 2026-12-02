from fastapi import FastAPI

from app import models
from app.database import Base,engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Manager API", version="0.1.0")

@app.get("/health")
def health_check():
    return {"status": "ok"}