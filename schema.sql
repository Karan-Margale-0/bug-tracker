CREATE TABLE IF NOT EXISTS bugs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT NOT NULL,
    steps      TEXT NOT NULL,
    expected   TEXT NOT NULL DEFAULT '',
    actual     TEXT NOT NULL DEFAULT '',
    severity   TEXT NOT NULL CHECK (severity IN ('Low', 'Medium', 'High', 'Critical')),
    status     TEXT NOT NULL DEFAULT 'Open'
               CHECK (status IN ('Open', 'In progress', 'Ready to retest', 'Closed')),
    assignee   TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS comments (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    bug_id     INTEGER NOT NULL REFERENCES bugs (id) ON DELETE CASCADE,
    body       TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_bugs_status ON bugs (status);
CREATE INDEX IF NOT EXISTS idx_comments_bug ON comments (bug_id);
