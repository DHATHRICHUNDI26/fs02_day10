
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Tasks API")

# Pydantic model
class Task(BaseModel):
    title: str
    description: str
    completed: bool = False


# In-memory storage
tasks = {}
next_id = 1


# GET all tasks
@app.get("/tasks")
def get_tasks():
    return list(tasks.values())


# GET task by ID
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]


# POST create task
@app.post("/tasks", status_code=201)
def create_task(task: Task):
    global next_id

    task_data = task.model_dump()
    task_data["id"] = next_id

    tasks[next_id] = task_data
    next_id += 1

    return task_data


# PUT update task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task_data = task.model_dump()
    task_data["id"] = task_id

    tasks[task_id] = task_data
    return task_data


# DELETE task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    del tasks[task_id]

    return {"message": "Task deleted successfully"}
