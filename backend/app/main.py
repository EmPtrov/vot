import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from .db import connect, init_db


class TaskIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    done: bool = False


class Task(TaskIn):
    id: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Task Manager", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
    except psycopg.OperationalError:
        raise HTTPException(503, "Database unavailable")
    return {"status": "ready"}


@app.get("/api/tasks", response_model=list[Task])
def list_tasks():
    with connect() as conn:
        return conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()


@app.post("/api/tasks", response_model=Task, status_code=201)
def create_task(task: TaskIn):
    with connect() as conn:
        return conn.execute(
            "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING *",
            (task.title, task.done),
        ).fetchone()


@app.put("/api/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task: TaskIn):
    with connect() as conn:
        row = conn.execute(
            "UPDATE tasks SET title = %s, done = %s WHERE id = %s RETURNING *",
            (task.title, task.done, task_id),
        ).fetchone()
    if row is None:
        raise HTTPException(404, "Task not found")
    return row


@app.delete("/api/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    with connect() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    if cur.rowcount == 0:
        raise HTTPException(404, "Task not found")
    return Response(status_code=204)


# Само за локална разработка. В контейнерите страницата се сервира от nginx.
if os.getenv("FRONTEND_DIR"):
    app.mount("/", StaticFiles(directory=os.environ["FRONTEND_DIR"], html=True))
