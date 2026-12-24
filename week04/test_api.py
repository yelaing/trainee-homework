#!/usr/bin/env python3
"""接口自测 —— 一条命令跑完全部用例。

    python test_api.py

它会在随机端口上用临时数据库起一份服务，跑完自动关掉，不碰你的 todos.db。
全部通过时退出码 0，有失败退出码 1。

这份脚本本身也是"我确实测过"的证据：交作业时截一张它的输出图。
"""

import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer

import app as appmod

PORT = None
BASE = None
results: list[tuple[str, bool, str]] = []


def start_server() -> ThreadingHTTPServer:
    """用临时数据库起服务，返回 httpd。"""
    tmpdir = tempfile.mkdtemp(prefix="todo_test_")
    appmod.DB_PATH = os.path.join(tmpdir, "test.db")
    appmod.init_db()
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), appmod.TodoHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def call(method: str, path: str, body=None):
    """发一个请求，返回 (状态码, 解析后的响应体)。"""
    url = BASE + path
    data = None
    if body is not None:
        if isinstance(body, (dict, list)):
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        else:
            data = body.encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def check(name: str, got, expect) -> None:
    ok = got == expect
    results.append((name, ok, f"期望 {expect}，实际 {got}"))


def main() -> int:
    global PORT, BASE

    httpd = start_server()
    PORT = httpd.server_address[1]
    BASE = f"http://127.0.0.1:{PORT}"

    try:
        # ---- 空库
        check("空库 GET /todos 返回 404", call("GET", "/todos")[0], 404)

        # ---- 新增
        code, todo1 = call("POST", "/todos", {"title": "买菜"})
        check("POST /todos 返回 201", code, 201)
        check("POST 返回体带 id", isinstance(todo1.get("id"), int), True)
        check("POST 返回 done 默认 False", todo1.get("done"), False)

        code, todo2 = call("POST", "/todos", {"title": "写周报", "done": True})
        check("POST 带 done=True 返回 201", code, 201)
        check("POST 带 done=True 生效", todo2.get("done"), True)

        # ---- 查询全部
        code, todos = call("GET", "/todos")
        check("GET /todos 返回 200", code, 200)
        check("GET /todos 返回 2 条", len(todos), 2)
        check("按 id 升序排列", [t["id"] for t in todos], [todo1["id"], todo2["id"]])

        # ---- 关键词过滤
        code, filtered = call("GET", "/todos?q=" + urllib.parse.quote("买"))
        check("GET /todos?q=买 返回 200", code, 200)
        check("过滤只命中买菜", [t["title"] for t in filtered], ["买菜"])

        check("GET /todos?q=zzz 无匹配返回 404", call("GET", "/todos?q=zzz")[0], 404)

        # ---- 单条
        code, one = call("GET", f"/todos/{todo1['id']}")
        check("GET /todos/{id} 返回 200", code, 200)
        check("单条内容正确", one.get("title"), "买菜")
        check("GET /todos/9999 返回 404", call("GET", "/todos/9999")[0], 404)
        check("GET /todos/abc 返回 404", call("GET", "/todos/abc")[0], 404)

        # ---- 400 各种姿势
        check("坏 JSON 返回 400", call("POST", "/todos", "{bad json")[0], 400)
        check("空请求体返回 400", call("POST", "/todos", "")[0], 400)
        check("缺 title 返回 400", call("POST", "/todos", {"done": False})[0], 400)
        check("title 空白返回 400", call("POST", "/todos", {"title": "   "})[0], 400)
        check("title 非字符串返回 400", call("POST", "/todos", {"title": 123})[0], 400)
        check("done 非布尔返回 400", call("POST", "/todos", {"title": "x", "done": "yes"})[0], 400)
        check("顶层不是对象返回 400", call("POST", "/todos", ["a", "b"])[0], 400)

        # ---- 404 / 405
        check("未知路径返回 404", call("GET", "/nope")[0], 404)
        check("PUT 返回 405", call("PUT", "/todos", {})[0], 405)
        check("DELETE 返回 405", call("DELETE", "/todos")[0], 405)

        # ---- 持久化：重启服务后数据还在
        httpd.shutdown()
        httpd.server_close()
        httpd = ThreadingHTTPServer(("127.0.0.1", PORT), appmod.TodoHandler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        code, after = call("GET", "/todos")
        check("重启后数据仍在", (code, len(after)), (200, 2))

    finally:
        httpd.shutdown()
        httpd.server_close()

    # ---- 打印结果
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f"\n接口自测：{passed}/{total} 通过\n" + "-" * 46)
    for name, ok, detail in results:
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] {name}" + ("" if ok else f"\n       {detail}"))
    print("-" * 46)
    print("全部通过 ✅" if passed == total else f"有 {total - passed} 项失败 ❌")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
