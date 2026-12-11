import os

from dotenv import load_dotenv
from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse

from .service import NotFound, TaskService, ValidationError

load_dotenv()


def build_repository():
    """The ONLY place that knows which storage is used."""
    dsn = os.getenv("DATABASE_URL")
    if dsn:
        from .postgres_repo import PostgresTaskRepository
        return PostgresTaskRepository(dsn)
    from .memory_repo import MemoryTaskRepository
    return MemoryTaskRepository()


service = TaskService(build_repository())
app = FastAPI(title="Task API", version="3.0", description="CRUD API backed by Postgres (or memory if DATABASE_URL is unset).")


def error(status: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": message})


@app.get("/")
def root():
    return {"name": "Task API", "version": "3.0", "endpoints": ["/tasks", "/health"]}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks():
    return service.list()


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    try:
        return service.get(task_id)
    except NotFound as e:
        return error(404, str(e))


@app.post("/tasks", status_code=201)
def create_task(body: dict = None):
    try:
        return JSONResponse(status_code=201, content=service.create(body))
    except ValidationError as e:
        return error(400, str(e))


@app.put("/tasks/{task_id}")
def update_task(task_id: int, body: dict = None):
    try:
        return service.update(task_id, body)
    except ValidationError as e:
        return error(400, str(e))
    except NotFound as e:
        return error(404, str(e))


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    try:
        service.delete(task_id)
        return Response(status_code=204)
    except NotFound as e:
        return error(404, str(e))
