#!/usr/bin/env python3
"""待办清单服务 —— 阶段一结业项目

第 3 版：实现查询接口 GET /todos、GET /todos?q=关键词、GET /todos/{id}。
新增还没开始写。
"""

import argparse
import json
import sqlite3
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

DB_PATH = "todos.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS todos (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    done       INTEGER NOT NULL DEFAULT 0,
    created_at TEXT    NOT NULL
);
"""


def connect() -> sqlite3.Connection:
    """每次请求开一条连接。sqlite3 的连接不能跨线程共享，这样最省心。"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.execute(SCHEMA)


def row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"]),
        "created_at": row["created_at"],
    }


def list_todos(keyword: str | None) -> list[dict]:
    with connect() as conn:
        if keyword:
            cur = conn.execute(
                "SELECT * FROM todos WHERE title LIKE ? ORDER BY id",
                (f"%{keyword}%",),
            )
        else:
            cur = conn.execute("SELECT * FROM todos ORDER BY id")
        return [row_to_dict(r) for r in cur.fetchall()]


def get_todo(todo_id: int) -> dict | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
        return row_to_dict(row) if row else None


class TodoHandler(BaseHTTPRequestHandler):
    server_version = "TodoServer/1.0"

    def send_json(self, status: int, payload) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, status: int, message: str) -> None:
        self.send_json(status, {"error": message})

    def log_message(self, fmt, *args):
        sys.stderr.write(f"[{self.log_date_time_string()}] {fmt % args}\n")

    def do_GET(self) -> None:
        parts = urlsplit(self.path)

        if parts.path == "/todos":
            qs = parse_qs(parts.query)
            keyword = (qs.get("q") or [""])[0].strip()
            todos = list_todos(keyword or None)
            if not todos:
                self.send_error_json(404, f"没有找到待办（关键词：{keyword or '无'}）")
                return
            self.send_json(200, todos)
            return

        if parts.path.startswith("/todos/"):
            tail = parts.path[len("/todos/"):]
            if not tail.isdigit():
                self.send_error_json(404, f"路径不存在：{parts.path}")
                return
            todo = get_todo(int(tail))
            if todo is None:
                self.send_error_json(404, f"id={tail} 的待办不存在")
                return
            self.send_json(200, todo)
            return

        self.send_error_json(404, f"路径不存在：{parts.path}")


def main() -> int:
    global DB_PATH

    parser = argparse.ArgumentParser(description="待办清单服务")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址，默认 127.0.0.1")
    parser.add_argument("--port", type=int, default=8000, help="监听端口，默认 8000")
    parser.add_argument("--db", default="todos.db", help="SQLite 文件路径，默认 todos.db")
    args = parser.parse_args()

    DB_PATH = args.db
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    init_db()

    httpd = ThreadingHTTPServer((args.host, args.port), TodoHandler)
    print(f"待办清单服务已启动：http://{args.host}:{args.port}")
    print(f"数据库：{Path(DB_PATH).resolve()}")
    print("按 Ctrl+C 停止")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
