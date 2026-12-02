from fastapi import FastAPI

from app import models
from app.database import Base,engine
from app.routers import auth,tasks

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Manager API", version="0.1.0")
app.include_router(auth.router)
app.include_router(tasks.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}