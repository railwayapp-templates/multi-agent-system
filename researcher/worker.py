import os
import json
import time
from openai import OpenAI
from shared import get_db, get_redis, complete_task, create_task, get_task

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

startup_delay = int(os.environ.get("STARTUP_DELAY_SECONDS", "0"))
time.sleep(startup_delay)

def run():
    r = get_redis()
    print("Researcher agent started, waiting for tasks...")

    while True:
        _, message = r.brpop("queue:researcher")
        data = json.loads(message)
        task_id = data["task_id"]

        conn = get_db()
        task = get_task(conn, task_id)
        topic = task["input"]["topic"]

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a research assistant. Provide detailed findings on the given topic."},
                {"role": "user", "content": f"Research this topic: {topic}"},
            ],
        )
        research = response.choices[0].message.content

        complete_task(conn, task_id, {"research": research})

        writer_task_id = create_task(conn, "writer", {"topic": topic, "research": research}, parent_id=task_id)
        r.lpush("queue:writer", json.dumps({"task_id": writer_task_id}))
        conn.close()

        print(f"Research complete for task {task_id}, dispatched to writer")

if __name__ == "__main__":
    run()
