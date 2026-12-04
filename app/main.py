from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app import models  # noqa: F401
from app.database import Base, engine
from app.routers import auth, tasks

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Manager API", version="0.1.0")
app.include_router(auth.router)
app.include_router(tasks.router)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")


@app.get("/health")
def health_check():
    return {"status": "ok"}