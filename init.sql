CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    parent_task_id TEXT REFERENCES tasks(id),
    agent_role TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    input JSONB NOT NULL,
    output JSONB,
    created_at TIMESTAMPTZ DEFAULT now()
);
