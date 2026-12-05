from fastapi import FastAPI, HTTPException, Depends, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import date

from database import get_db
from models import Task
app = FastAPI(title="Tasks API")

# Custom exception
class TaskNotFound(Exception):
    def __init__(self, task_id: int):
        self.task_id = task_id


# Handler for TaskNotFound
@app.exception_handler(TaskNotFound)
async def task_not_found_handler(
    request: Request,
    exc: TaskNotFound
):
    
    return JSONResponse(
    status_code=404,
    media_type="application/problem+json",
    content={
        "type": "https://api.example.com/errors/task-not-found",
        "title": "Task Not Found",
        "status": 404,
        "detail": f"Task with ID {exc.task_id} was not found"
    }
)


# Handler for validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
    status_code=422,
    media_type="application/problem+json",
    content={
        "type": "https://api.example.com/errors/validation-error",
        "title": "Validation Error",
        "status": 422,
        "detail": str(exc.errors())
    }
)
# Pydantic model
class TaskSchema(BaseModel):
    title: str
    description: str
    completed: bool = False
    due_date: date | None = None
from datetime import date

class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    completed: bool | None = None
    due_date: date | None = None

# GET all tasks
@app.get("/tasks")
def get_tasks(db: Session = Depends(get_db)):
    return db.query(Task).all()


# GET task by ID
@app.get("/tasks/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)

    if task is None:
        raise TaskNotFound(task_id)

    return task


# POST create task
@app.post("/tasks", status_code=201)
def create_task(task: TaskSchema, db: Session = Depends(get_db)):
    db_task = Task(**task.model_dump())

    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    return db_task


# PUT update task
@app.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    task: TaskSchema,
    db: Session = Depends(get_db)
):
    db_task = db.get(Task, task_id)

    if db_task is None:
        raise TaskNotFound(task_id)

    for key, value in task.model_dump().items():
        setattr(db_task, key, value)

    db.commit()
    db.refresh(db_task)

    return db_task

@app.patch("/tasks/{task_id}")
def patch_task(
    task_id: int,
    task: TaskUpdate,
    db: Session = Depends(get_db)
):
    db_task = db.get(Task, task_id)

    if db_task is None:
        raise TaskNotFound(task_id)

    update_data = task.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_task, key, value)

    db.commit()
    db.refresh(db_task)

    return db_task
# DELETE task
@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.get(Task, task_id)

    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(db_task)
    db.commit()

    return Response(status_code=204)
