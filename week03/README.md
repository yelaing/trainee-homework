# 第 3 周 · 网络、HTTP、JSON、SQL

截止：2026-12-23 23:59（北京时间）

## 要交什么

三张截图放在这里：

1. `curl -v` 请求一个网站的输出
2. 浏览器开发者工具「网络」面板里的一个请求（能看到请求头和状态码）
3. SQL 之母的闯关进度

## 我的说明

### 交了哪些图

| 文件 | 是什么 |
|---|---|
| `curl-v.png` | `curl -v https://www.zstack.io/` 的输出（连接 → 请求行 → 状态行 → 响应头） |
| `network-headers.png` | DevTools → Network，选中 `www.zstack.io` 这条 document 请求：General 里 `GET`、`200 OK`，Request headers 展开 |
| `network.png` | 同一份 Network 面板的全貌（306 requests / 445 kB transferred / 6.67 s） |
| `sqlmother.png` | SQL 之母第 25 关「查询进阶 - 组合查询」，执行结果 ✅ 正确 |
| `sqlmother-levels.png` | SQL 之母主线关卡列表（1–30） |

### curl -v 看到的

第一遍直接跑挂了：

```
curl: (35) schannel: next InitializeSecurityContext failed: CRYPT_E_REVOCATION_OFFLINE
```

Windows 自带的 curl 用的是 schannel，会去查证书吊销，这台机器网络到不了吊销服务器。加 `--ssl-no-revoke` 就过了。

之后输出里从上往下是：

- `* IPv4: 119.23.84.246`、`* Established connection to www.zstack.io (119.23.84.246 port 443)` —— TCP 连上了
- `* ALPN: server accepted http/1.1` —— TLS 握手，协商出 HTTP/1.1（schannel 不支持 h2，所以不是 HTTP/2）
- `> GET / HTTP/1.1`、`> Host: www.zstack.io`、`> User-Agent: curl/8.23.0`、`> Accept: */*` —— 发出去的请求行和请求头
- `< HTTP/1.1 200 OK` —— 状态行
- `< Content-Type: text/html;charset=utf-8`、`< Transfer-Encoding: chunked`、`< Connection: keep-alive`、`< Server: nginx/1.30.7` —— 响应头

### Network 面板看到的

F12 → Network → 刷新。页面加载完一共 306 个请求、445 kB transferred、Finish 6.67 s。

选中 `www.zstack.io` 这条：

- Request URL：`https://www.zstack.io/`
- Request Method：`GET`
- Status Code：`200 OK`
- Remote Address：`119.23.84.246:443`
- Referrer Policy：`strict-origin-when-cross-origin`

Request headers 里能看到 `Accept`、`Accept-Encoding: gzip, deflate, br, zstd`、`Accept-Language: zh-CN,zh;q=0.9`、`Connection: keep-alive`、`Cookie` 这些。

Response headers 里是 `Content-Type: text/html;charset=utf-8`、`Content-Encoding: gzip`、`Server: nginx/1.30.7`、`Referrer-Policy` 这些。

### SQL 之母

主线 1–30 关，做到第 25 关「查询进阶 - 组合查询」：

- 基础语法 1–13：全表查询、选择查询、别名、常量运算、where、运算符、空值、模糊查询、逻辑运算、去重、排序、limit、case
- 函数 14–16：时间函数、字符串处理、聚合函数
- 分组聚合 17–19：单字段分组、多字段分组、having
- 关联查询 20–22：cross join、inner join、outer join
- 子查询 23–24：in 子查询、exists 子查询
- 组合查询 25：union all

每关都点了运行，执行结果都是 ✅ 正确。

> 培训组 12/17 通知：该网站完成闯关后不展示记录，第三周作业改为上传学习 / 挑战过程截图。所以这里放的是第 25 关执行通过时的页面（挑战过程截图）+ 关卡列表。

### 遇到的问题

**1. curl 报 CRYPT_E_REVOCATION_OFFLINE**

见上，加 `--ssl-no-revoke` 解决。

**2. Windows 的 curl 只能到 HTTP/1.1**

Linux 上一般是 `ALPN: server accepted h2`，Windows 的 schannel 后端不支持 HTTP/2，协商出来是 `http/1.1`。所以截图里是 HTTP/1.1，不是 HTTP/2。

**3. Network 面板里 document 请求被淹没**

页面加载完 300 多个请求，大部分是图片和第三方统计的 poll 轮询，document 请求被挤在中间找不到。

在过滤框里输 `resource-type:document` 才只剩 document 请求（`www.zstack.io` 和一条 chat 的）。最后选的是 `www.zstack.io` 那条。
