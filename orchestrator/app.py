import json
from fastapi import FastAPI, HTTPException
from shared import get_db, get_redis, create_task, get_task

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/tasks")
async def submit_task(topic: str):
    conn = get_db()
    r = get_redis()

    task_id = create_task(conn, "researcher", {"topic": topic})
    r.lpush("queue:researcher", json.dumps({"task_id": task_id}))
    conn.close()

    return {"task_id": task_id}

@app.get("/tasks/{task_id}")
async def check_task(task_id: str):
    conn = get_db()
    task = get_task(conn, task_id)
    conn.close()
    if not task:
        raise HTTPException(status_code=404, detail="not found")
    return task
