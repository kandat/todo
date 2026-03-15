import json
import uuid
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI()

DATA_FILE = Path("todos.json")


def load_todos() -> list[dict]:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return []


def save_todos(todos: list[dict]) -> None:
    DATA_FILE.write_text(json.dumps(todos, ensure_ascii=False, indent=2), encoding="utf-8")


class TodoCreate(BaseModel):
    title: str


class TodoUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None


@app.get("/todos")
def list_todos():
    return load_todos()


@app.post("/todos", status_code=201)
def create_todo(body: TodoCreate):
    if not body.title.strip():
        raise HTTPException(status_code=400, detail="title is required")
    todos = load_todos()
    todo = {
        "id": str(uuid.uuid4()),
        "title": body.title.strip(),
        "done": False,
        "created_at": datetime.now().isoformat(),
    }
    todos.append(todo)
    save_todos(todos)
    return todo


@app.put("/todos/{todo_id}")
def update_todo(todo_id: str, body: TodoUpdate):
    todos = load_todos()
    for todo in todos:
        if todo["id"] == todo_id:
            if body.title is not None:
                if not body.title.strip():
                    raise HTTPException(status_code=400, detail="title is required")
                todo["title"] = body.title.strip()
            if body.done is not None:
                todo["done"] = body.done
            save_todos(todos)
            return todo
    raise HTTPException(status_code=404, detail="todo not found")


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: str):
    todos = load_todos()
    new_todos = [t for t in todos if t["id"] != todo_id]
    if len(new_todos) == len(todos):
        raise HTTPException(status_code=404, detail="todo not found")
    save_todos(new_todos)


app.mount("/", StaticFiles(directory="static", html=True), name="static")
