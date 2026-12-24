#!/usr/bin/env python3
"""待办清单服务 —— 阶段一结业项目

纯标准库实现：http.server + sqlite3 + json，不依赖任何第三方包。
评审按 README 从零开始就能跑起来。

接口：
    GET  /todos              全部待办，JSON 数组
    GET  /todos?q=关键词     按标题模糊过滤；无匹配返回 404
    GET  /todos/{id}         单条；不存在返回 404
    POST /todos              新增，请求体 {"title": "...", "done": false}

错误码约定：
    400  请求体不是合法 JSON、缺 title、title 是空白字符串
    404  路径不存在 / 查询无结果 / id 不存在
    405  方法不支持
"""

import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone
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


# ---------------------------------------------------------------- 数据库

def connect() -> sqlite3.Connection:
    """每次请求开一条连接。sqlite3 的连接不能跨线程共享，这样最省心。"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 让查询结果能按列名取值
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.execute(SCHEMA)


def row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"]),  # SQLite 没有布尔类型，存的是 0/1
        "created_at": row["created_at"],
    }


def list_todos(keyword: str | None) -> list[dict]:
    with connect() as conn:
        if keyword:
            # LIKE 的通配符 % 就够用了；这里用参数化查询，不做字符串拼接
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


def create_todo(title: str, done: bool) -> dict:
    created_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO todos (title, done, created_at) VALUES (?, ?, ?)",
            (title, int(done), created_at),
        )
        conn.commit()
        new_id = cur.lastrowid
    return get_todo(new_id)


# ---------------------------------------------------------------- HTTP

class TodoHandler(BaseHTTPRequestHandler):
    server_version = "TodoServer/1.0"

    # ---- 工具方法

    def send_json(self, status: int, payload) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, status: int, message: str) -> None:
        self.send_json(status, {"error": message})

    def read_json_body(self) -> dict:
        """读请求体并解析成 dict。任何不合法的情形都抛 BadRequest。"""
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise BadRequest("Content-Length 不是数字")

        if length == 0:
            raise BadRequest("请求体是空的，需要 JSON，例如 {\"title\": \"买菜\"}")

        raw = self.rfile.read(length)
        try:
            # utf-8-sig：Windows 上的客户端（PowerShell 写文件、某些 HTTP 库）
            # 常常在请求体开头带 BOM，用 utf-8 会直接解不动。带上这个就都兼容了。
            data = json.loads(raw.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError) as e:
            raise BadRequest(f"请求体不是合法 JSON：{e}")

        if not isinstance(data, dict):
            raise BadRequest("请求体必须是一个 JSON 对象")

        return data

    def log_message(self, fmt, *args):
        # 默认日志太吵，只保留一行简洁的
        sys.stderr.write(f"[{self.log_date_time_string()}] {fmt % args}\n")

    # ---- 路由

    def do_GET(self) -> None:
        parts = urlsplit(self.path)

        if parts.path == "/todos":
            qs = parse_qs(parts.query)
            keyword = (qs.get("q") or [""])[0].strip()
            todos = list_todos(keyword or None)
            if not todos:
                # 有空库暂无数据 / 有关键词但没搜到，都按课表要求返回 404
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

    def do_POST(self) -> None:
        parts = urlsplit(self.path)
        if parts.path != "/todos":
            self.send_error_json(404, f"路径不存在：{parts.path}")
            return

        try:
            data = self.read_json_body()
        except BadRequest as e:
            self.send_error_json(400, str(e))
            return

        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            self.send_error_json(400, "title 必须是非空字符串")
            return

        done = data.get("done", False)
        if not isinstance(done, bool):
            self.send_error_json(400, "done 必须是 true 或 false")
            return

        todo = create_todo(title.strip(), done)
        self.send_json(201, todo)

    # 方法不支持时给 405，而不是 BaseHTTPRequestHandler 默认的 501
    def _method_not_allowed(self) -> None:
        self.send_error_json(
            405, f"{self.command} 不支持这个路径，/todos 只接受 GET 和 POST"
        )

    do_PUT = _method_not_allowed
    do_DELETE = _method_not_allowed
    do_PATCH = _method_not_allowed


class BadRequest(Exception):
    """请求体有问题，对应 HTTP 400。"""


def main() -> int:
    global DB_PATH  # 命令行传进来的数据库路径要给处理函数看到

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
