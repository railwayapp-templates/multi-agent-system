import os
import json
import uuid
import psycopg2
import redis

DATABASE_URL = os.environ["DATABASE_URL"]
REDIS_URL = os.environ["REDIS_URL"]

def get_db():
    return psycopg2.connect(DATABASE_URL)

def get_redis():
    return redis.from_url(REDIS_URL)

def create_task(conn, agent_role: str, input_data: dict, parent_id: str = None) -> str:
    task_id = str(uuid.uuid4())
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO tasks (id, parent_task_id, agent_role, status, input)
           VALUES (%s, %s, %s, 'pending', %s)""",
        (task_id, parent_id, agent_role, json.dumps(input_data)),
    )
    conn.commit()
    cur.close()
    return task_id

def complete_task(conn, task_id: str, output_data: dict):
    cur = conn.cursor()
    cur.execute(
        "UPDATE tasks SET status = 'completed', output = %s WHERE id = %s",
        (json.dumps(output_data), task_id),
    )
    conn.commit()
    cur.close()

def get_task(conn, task_id: str) -> dict:
    cur = conn.cursor()
    cur.execute("SELECT id, agent_role, status, input, output FROM tasks WHERE id = %s", (task_id,))
    row = cur.fetchone()
    cur.close()
    if not row:
        return None
    return {"id": row[0], "agent_role": row[1], "status": row[2], "input": row[3], "output": row[4]}
