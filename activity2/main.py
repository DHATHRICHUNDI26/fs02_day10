
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session 
from datetime import date
from database import get_db
from models import Task
from fastapi import Response
app = FastAPI(title="Tasks API")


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
        raise HTTPException(status_code=404, detail="Task not found")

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
        raise HTTPException(status_code=404, detail="Task not found")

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
        raise HTTPException(status_code=404, detail="Task not found")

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
