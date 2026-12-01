import sqlite3
import json
from pathlib import Path
from dataclasses import asdict


class ExperienceStore:
    def __init__(self, path="data/experience.db"):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                observation_json TEXT NOT NULL,
                action_name TEXT NOT NULL
            )
        """)
        self.connection.commit()

    def record(self, observation, action):
        payload = asdict(observation)
        self.connection.execute(
            "INSERT INTO observations (observation_json, action_name) VALUES (?, ?)",
            (json.dumps(payload), action.name),
        )
        self.connection.commit()

    def close(self):
        self.connection.close()
