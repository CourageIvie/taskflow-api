"""TaskFlow API: a small task tracker used as the base for a DevOps portfolio."""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app import models
from app.database import Base, engine, get_db
from app.schemas import TaskCreate, TaskOut, TaskUpdate

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("taskflow")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # For now we create tables at startup. In a later step we replace this
    # with proper database migrations (Alembic), which is what production teams use.
    Base.metadata.create_all(bind=engine)
    logger.info("TaskFlow API started, version=%s", APP_VERSION)
    yield
    logger.info("TaskFlow API shutting down")


app = FastAPI(title="TaskFlow API", version=APP_VERSION, lifespan=lifespan)


# ---------- Operational endpoints ----------
# Kubernetes and load balancers use these two endpoints to decide
# whether to restart the app (liveness) or send it traffic (readiness).

@app.get("/health", tags=["ops"])
def health():
    """Liveness: the process is running. Does NOT check dependencies."""
    return {"status": "ok", "version": APP_VERSION}


@app.get("/ready", tags=["ops"])
def ready(response: Response, db: Session = Depends(get_db)):
    """Readiness: the app can actually serve requests (database reachable)."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception:
        logger.exception("Readiness check failed: database unreachable")
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "not ready", "reason": "database unreachable"}


# ---------- Business endpoints ----------

@app.post("/tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = models.Task(**payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    logger.info("Created task id=%s", task.id)
    return task


@app.get("/tasks", response_model=list[TaskOut], tags=["tasks"])
def list_tasks(db: Session = Depends(get_db)):
    return db.scalars(select(models.Task).order_by(models.Task.id)).all()


@app.get("/tasks/{task_id}", response_model=TaskOut, tags=["tasks"])
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(models.Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskOut, tags=["tasks"])
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = db.get(models.Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(models.Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    logger.info("Deleted task id=%s", task_id)
