import os
import json
import time
from openai import OpenAI
from shared import get_db, get_redis, complete_task, get_task

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

startup_delay = int(os.environ.get("STARTUP_DELAY_SECONDS", "0"))
time.sleep(startup_delay)

def run():
    r = get_redis()
    print("Writer agent started, waiting for tasks...")

    while True:
        _, message = r.brpop("queue:writer")
        data = json.loads(message)
        task_id = data["task_id"]

        conn = get_db()
        task = get_task(conn, task_id)
        topic = task["input"]["topic"]
        research = task["input"]["research"]

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a writer. Turn the research into a clear, well-structured article."},
                {"role": "user", "content": f"Topic: {topic}\n\nResearch:\n{research}"},
            ],
        )
        article = response.choices[0].message.content

        complete_task(conn, task_id, {"article": article})
        conn.close()

        print(f"Article written for task {task_id}")

if __name__ == "__main__":
    run()
