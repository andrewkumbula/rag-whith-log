"""
Класс для логирования взаимодействий в SQLite базу данных.

Хранит:
- Вопросы пользователей
- Ответы ассистента
- Метаданные (время, источник, user_id для Telegram)
- Статус (из кеша или новый запрос)
"""

import csv
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


class DatabaseLogger:
    """Логирование взаимодействий пользователей с RAG-ассистентом."""

    def __init__(self, db_path: str = "logs.db"):
        self.db_path = Path(db_path)
        self._init_database()

    def _init_database(self) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                source TEXT NOT NULL,
                user_id TEXT,
                username TEXT,
                from_cache INTEGER NOT NULL DEFAULT 0,
                response_time_ms INTEGER NOT NULL,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()

    def log_interaction(
        self,
        query: str,
        response: str,
        source: str,
        response_time_ms: int,
        user_id: Optional[str] = None,
        username: Optional[str] = None,
        from_cache: bool = False,
        tags: Optional[str] = None,
    ) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO interactions
                (query, response, source, user_id, username, from_cache,
                 response_time_ms, tags, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            query,
            response,
            source,
            user_id,
            username,
            1 if from_cache else 0,
            response_time_ms,
            tags,
            datetime.now().isoformat(),
        ))
        row_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return row_id

    def get_stats(self) -> Dict[str, Any]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM interactions")
        total = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM interactions WHERE from_cache = 1")
        cache_hits = cursor.fetchone()[0]

        cursor.execute("SELECT AVG(response_time_ms) FROM interactions")
        avg_time = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(DISTINCT user_id) FROM interactions WHERE user_id IS NOT NULL")
        unique_users = cursor.fetchone()[0]

        cursor.execute("""
            SELECT source, COUNT(*) FROM interactions GROUP BY source
        """)
        by_source = {row[0]: row[1] for row in cursor.fetchall()}

        cursor.execute("""
            SELECT query, COUNT(*) as cnt
            FROM interactions
            GROUP BY LOWER(TRIM(query))
            ORDER BY cnt DESC
            LIMIT 5
        """)
        popular_queries = [{"query": row[0], "count": row[1]} for row in cursor.fetchall()]

        cursor.execute("SELECT MIN(created_at), MAX(created_at) FROM interactions")
        dates = cursor.fetchone()

        conn.close()

        cache_rate = (cache_hits / total * 100) if total > 0 else 0

        return {
            "total_interactions": total,
            "cache_hits": cache_hits,
            "cache_hit_rate": round(cache_rate, 1),
            "avg_response_time_ms": round(avg_time, 1),
            "unique_users": unique_users,
            "by_source": by_source,
            "popular_queries": popular_queries,
            "oldest_entry": dates[0],
            "newest_entry": dates[1],
            "db_size_mb": round(self.db_path.stat().st_size / (1024 * 1024), 2)
            if self.db_path.exists() else 0,
        }

    def export_to_csv(self, csv_path: str = "logs_export.csv") -> str:
        output = Path(csv_path)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, created_at, query, response, source, user_id, username,
                   from_cache, response_time_ms, tags
            FROM interactions
            ORDER BY id
        """)
        rows = cursor.fetchall()
        conn.close()

        with open(output, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "id", "created_at", "query", "response", "source",
                "user_id", "username", "from_cache", "response_time_ms", "tags",
            ])
            writer.writerows(rows)

        return str(output.resolve())

    def clear(self) -> None:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM interactions")
        conn.commit()
        conn.close()
