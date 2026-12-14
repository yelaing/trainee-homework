#!/usr/bin/env python3
"""按部门统计通讯录人数。

用法：
    python dept_stats.py                 # 默认读同目录的 contacts.json
    python dept_stats.py other.json      # 读指定文件

输出示例：
    部门人数统计（共 18 人 / 6 个部门）
    ----------------------------------------
    研发中心       5 人  ###################
    交付部         4 人  ###############
    ...
"""

import json
import sys
from collections import Counter
from pathlib import Path


def load_contacts(path: Path) -> list[dict]:
    """读 JSON 文件，返回联系人列表。文件不存在或格式不对都给出可读的错误。"""
    if not path.exists():
        raise FileNotFoundError(f"找不到文件：{path}")

    # utf-8-sig：Windows 记事本存出来的文件带 BOM，用普通 utf-8 读会
    # 在第一个字符上炸掉；utf-8-sig 会自动吃掉 BOM，没 BOM 的文件也照常读。
    with path.open("r", encoding="utf-8-sig") as f:
        data = json.load(f)  # 格式错了这里会抛 json.JSONDecodeError

    # 兼容两种结构：顶层是 {"contacts": [...]} 或顶层直接是 [...]
    contacts = data.get("contacts", []) if isinstance(data, dict) else data
    if not isinstance(contacts, list):
        raise ValueError("JSON 里的 contacts 字段应该是一个列表")

    return contacts


def count_by_dept(contacts: list[dict]) -> Counter:
    """统计每个部门的人数。缺失 dept 字段的归到「未分配」。"""
    return Counter(
        (c.get("dept") or "未分配").strip() for c in contacts
    )


def render(counts: Counter) -> str:
    """把统计结果排成对齐的表格文本。按人数从多到少排，人数相同按部门名排。"""
    total = sum(counts.values())
    # sorted 的 key 用 (-人数, 部门名)：先按人数倒序，再按名字正序
    rows = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))

    width = max((len(dept) for dept, _ in rows), default=0)
    # 中文字符在终端占两格，简单用「字符数」对齐会歪，这里用显示宽度对齐
    def disp_len(s: str) -> int:
        return sum(2 if ord(ch) > 0x2E80 else 1 for ch in s)

    pad = max((disp_len(dept) for dept, _ in rows), default=0)
    bar_max = max((n for _, n in rows), default=1)

    lines = [f"部门人数统计（共 {total} 人 / {len(counts)} 个部门）"]
    lines.append("-" * 40)
    for dept, n in rows:
        spaces = " " * (pad - disp_len(dept))
        bar = "#" * max(1, round(n / bar_max * 20))
        lines.append(f"{dept}{spaces}  {n:>2} 人  {bar}")

    return "\n".join(lines)


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path(__file__).with_name("contacts.json")

    try:
        contacts = load_contacts(path)
    except FileNotFoundError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as e:
        print(f"错误: JSON 格式不合法 —— 第 {e.lineno} 行第 {e.colno} 列：{e.msg}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1

    if not contacts:
        print("通讯录是空的，没什么好统计的。")
        return 0

    print(render(count_by_dept(contacts)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
