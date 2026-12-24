#!/usr/bin/env python3
"""待办清单服务 —— 阶段一结业项目

第 1 版：HTTP 服务骨架。能启动和停止，接口还没实现。
"""

import argparse
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DB_PATH = "todos.db"


class TodoHandler(BaseHTTPRequestHandler):
    server_version = "TodoServer/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write(f"[{self.log_date_time_string()}] {fmt % args}\n")


def main() -> int:
    global DB_PATH

    parser = argparse.ArgumentParser(description="待办清单服务")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址，默认 127.0.0.1")
    parser.add_argument("--port", type=int, default=8000, help="监听端口，默认 8000")
    parser.add_argument("--db", default="todos.db", help="SQLite 文件路径，默认 todos.db")
    args = parser.parse_args()

    DB_PATH = args.db
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)

    httpd = ThreadingHTTPServer((args.host, args.port), TodoHandler)
    print(f"待办清单服务已启动：http://{args.host}:{args.port}")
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
