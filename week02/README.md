# 第 2 周 · Python 入门

截止：2026-12-16 23:59（北京时间）

## 要交什么

一个 Python 脚本：读一个 JSON 通讯录文件，按部门统计人数后打印出来。

- 脚本和你用来测试的 JSON 文件都放在这里
- 在下面贴一次运行的输出

## 我的说明

### 做了什么

`dept_stats.py`：读 `contacts.json`，按部门统计人数，按人数从多到少打印成对齐的表格。

文件：

- `dept_stats.py` —— 统计脚本
- `contacts.json` —— 测试用的通讯录（18 人 / 6 个部门，数据是假的）

### 怎么运行

```bash
python3 dept_stats.py                # 读同目录的 contacts.json
python3 dept_stats.py other.json     # 读指定文件
```

### 运行输出

```bash
$ python3 dept_stats.py
部门人数统计（共 18 人 / 6 个部门）
----------------------------------------
研发中心     5 人  ####################
交付部       4 人  ################
市场部       3 人  ############
产品部       2 人  ########
人力资源部   2 人  ########
财务部       2 人  ########
```

异常情况：

```bash
$ python3 dept_stats.py 不存在.json
错误: 找不到文件：不存在.json
$ echo $?
1

$ echo '{bad json' > bad.json && python3 dept_stats.py bad.json
错误: JSON 格式不合法 —— 第 1 行第 2 列：Expecting property name enclosed in double quotes
$ echo $?
1
```

### 遇到的问题

**1. Windows 下中文读不出来**

最开始的写法是 `json.load(open("contacts.json"))`，在 Windows 上直接报 `UnicodeDecodeError`——因为系统默认用 GBK 打开文件，而文件是 UTF-8。

改成 `path.open("r", encoding="utf-8")` 能解决大部分情况。但后来又踩到一层：如果用记事本存过这个 JSON，文件开头会带 BOM（`EF BB BF`），用 `utf-8` 读还是会在第一个字符上炸，报「Unexpected UTF-8 BOM」。

最后用 `utf-8-sig`：带 BOM 会自动吃掉，不带 BOM 的也照常读。

**2. 终端里中文表格对不齐**

一开始想用 `f"{dept:<10}{n}"` 做左对齐，结果输出是歪的。

原因是 `<10` 补的是**字符数**，而一个汉字在等宽终端里占两格。所以「研发中心」只有 4 个字符但占 8 格，「产品部」3 个字符占 6 格，按字符数补齐自然对不上。

改法是自己算显示宽度，CJK 字符记 2：

```python
def disp_len(s):
    return sum(2 if ord(ch) > 0x2E80 else 1 for ch in s)
```

**3. 排序不稳定**

只按人数倒序排的话，人数相同的几个部门（比如都是 2 人的）顺序不确定。

改成给 `sorted` 传一个元组 key：`(-kv[1], kv[0])`。第一项取负数实现人数倒序，第二项让同人数的按部门名正序，输出就固定了。

**4. 少一个字段就崩**

通讯录里如果有人没有 `dept` 字段，`c["dept"]` 会抛 `KeyError`。改成 `c.get("dept") or "未分配"`，同时兜住 `None`、空串和字段缺失三种情况。

**5. 顶层结构写成两种都支持**

不确定别人给的 JSON 是 `{"contacts": [...]}` 还是直接一个列表，所以两种都处理：

```python
contacts = data.get("contacts", []) if isinstance(data, dict) else data
```

### 其他

- 用 `collections.Counter` 统计，比手写 `d[k] = d.get(k, 0) + 1` 干净
- 三种异常（文件不存在 / JSON 格式错 / 结构不对）分别捕获，都 `return 1`，让 shell 里 `$?` 能看出失败
- 脚本用 `if __name__ == "__main__"` 包住入口，方便以后被 import 复用
