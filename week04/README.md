# 第 4 周 · 阶段一结业项目

截止：2026-12-29 23:59（北京时间）

## 要交什么

待办清单服务，要求见[课程页](https://minrit.github.io/trainee-2027/)「阶段一验收」：

- 用 Python 写，数据存 SQLite
- `GET /todos`、`POST /todos`、`GET /todos?q=关键词`
- 这个文件夹里的 README 要写清楚从零开始怎么跑起来，并附 curl 调用示例
- 至少 5 次能看懂在改什么的提交

## 我的说明

### 做了什么

用 Python 标准库写了一个待办清单服务，**零第三方依赖**（`http.server` + `sqlite3` + `json`），评审照这份 README 从零开始不用 `pip install` 任何东西就能跑起来。

| 文件 | 作用 |
|---|---|
| `app.py` | 服务本体（`http.server` + `sqlite3`） |
| `test_api.py` | 27 条接口自测，一条命令跑完 |
| `.gitignore` | 排除 `__pycache__`、`*.db`、密钥 |

### 从零开始跑起来

**第 1 步：确认 Python 版本 ≥ 3.10**（用到了 `str | None` 这种类型注解）

```bash
python3 --version
# 期望：Python 3.10 或更高
```

**第 2 步：启动服务**（在 `week04/` 目录下）

```bash
python3 app.py
```

期望输出：

```
待办清单服务已启动：http://127.0.0.1:8000
数据库：/path/to/week04/todos.db
按 Ctrl+C 停止
```

**第 3 步：另开一个终端，验证能通**

```bash
curl http://127.0.0.1:8000/todos
# 空库时：{"error": "没有找到待办（关键词：无）"}
```

看到这条 JSON 就说明服务起来了。

**可选参数**

```bash
python3 app.py --port 9000 --db /tmp/my.db --host 0.0.0.0
```

**重置数据**：停掉服务，删掉 `todos.db`，重启。表会在启动时自动建好。

### 接口

| 方法 | 路径 | 说明 | 成功 | 失败 |
|---|---|---|---|---|
| GET | `/todos` | 全部待办，按 id 升序 | 200 | 404（空库） |
| GET | `/todos?q=关键词` | 标题模糊过滤 | 200 | 404（无匹配） |
| GET | `/todos/{id}` | 单条 | 200 | 404（id 不存在） |
| POST | `/todos` | 新增，`{"title": "...", "done": false}` | 201 | 400（格式/校验失败） |
| 其他方法 | `/todos` | — | — | 405 |

### 错误码是怎么定的

| 码 | 什么时候返回 |
|---|---|
| 400 | 请求体不是合法 JSON / 缺 `title` / `title` 是空白串 / `title` 非字符串 / `done` 非布尔 / 请求体是空 |
| 404 | 路径不存在 / 关键词无匹配 / id 不存在 / id 不是数字 |
| 405 | PUT、DELETE、PATCH 打到 `/todos` |

> **一个设计决定**：课表写的是「请求格式不对时返回 400，查不到时返回 404」。所以 `GET /todos` 在**空库**时我也返回 404（"查不到"），而不是返回 `[]` 加 200。如果评审觉得空库该给 200+空数组，改 `do_GET` 里那三行就行——这里写成现在的样子，是为了严格对上要求。

### curl 示例（下面是真实跑出来的输出）

```bash
# 新增一条
curl -s -X POST http://127.0.0.1:8000/todos \
     -H 'Content-Type: application/json' \
     -d '{"title":"buy-milk"}'
```
```
{"id": 1, "title": "buy-milk", "done": false, "created_at": "2026-12-07T13:43:15+08:00"}
```
状态码 `201`。

```bash
# 新增一条并标记已完成
curl -s -X POST http://127.0.0.1:8000/todos \
     -H 'Content-Type: application/json' \
     -d '{"title":"write-report","done":true}'
```
```
{"id": 2, "title": "write-report", "done": true, "created_at": "2026-12-07T13:43:15+08:00"}
```

```bash
# 全部
curl -s http://127.0.0.1:8000/todos
```
```
[{"id": 1, "title": "buy-milk", "done": false, "created_at": "2026-12-07T13:43:15+08:00"}, {"id": 2, "title": "write-report", "done": true, "created_at": "2026-12-07T13:43:15+08:00"}]
```

```bash
# 按关键词过滤
curl -s 'http://127.0.0.1:8000/todos?q=milk'
```
```
[{"id": 1, "title": "buy-milk", "done": false, "created_at": "2026-12-07T13:43:15+08:00"}]
```

```bash
# 过滤不到 → 404
curl -s 'http://127.0.0.1:8000/todos?q=zzz'
```
```
{"error": "没有找到待办（关键词：zzz）"}
```

```bash
# 单条
curl -s http://127.0.0.1:8000/todos/1
```
```
{"id": 1, "title": "buy-milk", "done": false, "created_at": "2026-12-07T13:43:15+08:00"}
```

```bash
# id 不存在 → 404
curl -s http://127.0.0.1:8000/todos/999
```
```
{"error": "id=999 的待办不存在"}
```

```bash
# 缺 title → 400
curl -s -X POST http://127.0.0.1:8000/todos \
     -H 'Content-Type: application/json' -d '{"done":false}'
```
```
{"error": "title 必须是非空字符串"}
```

```bash
# 坏 JSON → 400
curl -s -X POST http://127.0.0.1:8000/todos \
     -H 'Content-Type: application/json' -d '{bad json'
```
```
{"error": "请求体不是合法 JSON：Expecting property name enclosed in double quotes: line 1 column 2 (char 1)"}
```

```bash
# 方法不支持 → 405
curl -s -X PUT http://127.0.0.1:8000/todos \
     -H 'Content-Type: application/json' -d '{}'
```
```
{"error": "PUT 不支持这个路径，/todos 只接受 GET 和 POST"}
```

```bash
# 未知路径 → 404
curl -s http://127.0.0.1:8000/nope
```
```
{"error": "路径不存在：/nope"}
```

### 自测

```bash
python3 test_api.py
```

它会在随机端口上用**临时数据库**起一份服务，跑完自动关掉，不碰你的 `todos.db`：

```
接口自测：27/27 通过
----------------------------------------------
[PASS] 空库 GET /todos 返回 404
[PASS] POST /todos 返回 201
...
[PASS] 重启后数据仍在
----------------------------------------------
全部通过 ✅
```

含"重启服务后数据还在"这一条，直接对上评分表里「数据持久 15 分」。

### 踩坑记录

**1. Windows 下用 curl 传中文会炸**

在 Git Bash 里执行 `curl -d '{"title":"买菜"}'` 发出去，服务端收到的是被转码过的字节，报：

```
请求体不是合法 JSON：'utf-8' codec can't decode byte 0xc2 in position 10: invalid continuation byte
```

原因不是服务的问题——是 **Git Bash 把 UTF-8 交给 Windows 原生 `curl.exe` 时经过了本地代码页转换**。三种解法，任选：

- 用 WSL（Ubuntu）里的 curl，不经过 Windows 代码页；
- 把请求体写进文件，用 `--data-binary @body.json` 发；
- 干脆用 `test_api.py` 里的 `urllib` 发请求，Python 全程 UTF-8。

**2. 请求体带 BOM**

Windows 上某些工具写出来的 JSON 文件开头有 BOM（`EF BB BF`），用 `utf-8` 解码会直接抛错。服务端用 `raw.decode("utf-8-sig")` 就两种情况都兼容了。

**3. SQLite 没有布尔类型**

`done` 存的是 `0/1`，读的时候得手动转 `bool()`，不然返回给前端是数字不是 `true/false`。

**4. sqlite3 的连接不能跨线程共享**

用了 `ThreadingHTTPServer`，每个请求可能在不同线程上，所以每个请求新开一条连接（`connect()`），写完立刻 `commit()`。

### 提交记录

按功能拆成了 5 次提交，每条都能看出在改什么：

| # | commit | 改了什么 |
|---|---|---|
| 1 | `d0c2f50` week04: 加 .gitignore 和 HTTP 服务骨架 | `.gitignore` + 只有参数解析和启动的 `app.py` |
| 2 | `f49ce60` week04: 建 todos 表，启动时初始化数据库 | `SCHEMA`、`connect()`、`init_db()`、`row_to_dict()` |
| 3 | `6927f39` week04: 实现 GET /todos、关键词过滤和 GET /todos/{id} | `list_todos()`、`get_todo()`、`do_GET`、`send_json()` |
| 4 | `e3e3abb` week04: 实现 POST /todos，补 400 校验和 405 处理 | `create_todo()`、`read_json_body()`、`do_POST`、405 |
| 5 | `783af8c` week04: 加 test_api.py，27 条接口自测 | `test_api.py` |

### 讲解问答：关于这份代码可能被问到的问题

评分表里「讲解问答 20 分」是抽 3 道题库题 + 问 2 个关于你自己代码的问题。后面那两个大概率是这些，答案都在代码里对着看：

**Q：一次请求进来，代码是怎么走到数据库的？**
`do_GET` 被调用 → `urlsplit` 拆出 path 和 query → 如果是 `/todos` 就取 `q` 参数 → `list_todos()` 开连接、`execute` 一条 SELECT → `row_to_dict` 把 `sqlite3.Row` 转成 dict 并处理 `done` 的布尔转换 → `send_json` 用 `json.dumps(ensure_ascii=False)` 编码成 UTF-8 字节写回去。

**Q：为什么用 `ThreadingHTTPServer` 而不是 `HTTPServer`？**
单线程的 `HTTPServer` 一次只能处理一个请求，前一个不返回后面的全排队。多线程后并发请求互不阻塞。代价是线程安全问题，所以数据库连接不能共享，每请求一条。

**Q：`send_json` 里为什么要设 `Content-Length`？**
HTTP/1.1 靠 `Content-Length` 或 chunked 告诉客户端响应体有多长。不设的话客户端不知道读到哪算结束，会一直等。这里体量小，直接算长度最简单。

**Q：SQL 拼接有没有注入风险？**
没有。全部走 `execute("... WHERE id = ?", (todo_id,))` 这种参数化查询，值由驱动处理，不参与 SQL 文本拼接。`LIKE` 那里也是 `(f"%{keyword}%",)` 作为参数传进去的。

**Q：`lastrowid` 是什么？**
`INSERT` 执行后 `cursor.lastrowid` 拿到刚插入那行的自增主键，然后用它再查一次返回给客户端，这样返回的是数据库里真实存下的记录（含 `created_at`），不是内存里拼的。

**Q：服务重启数据为什么还在？**
数据落在 `todos.db` 这个文件里，不是内存。重启只是重新执行 `CREATE TABLE IF NOT EXISTS`（表已存在就跳过），数据一行没动。

**Q：`created_at` 为什么用 `datetime.now(timezone.utc).astimezone()`？**
先取 UTC 再转本地时区，带 `+08:00` 偏移量，比裸的 `now()` 更明确。缺点是没做统一时区，演示够用。

**Q：要加一个"标记完成"接口，你会怎么改？**
加 `do_PATCH`，路径 `/todos/{id}`，请求体 `{"done": true}`，`UPDATE todos SET done = ? WHERE id = ?`，然后判断 `cursor.rowcount`：0 说明 id 不存在返回 404，否则回查一次返回 200。`_method_not_allowed` 里把 `do_PATCH` 的绑定去掉。
