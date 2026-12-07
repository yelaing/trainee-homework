#!/usr/bin/env bash
# count_txt.sh —— 统计指定目录（含所有子目录）下 .txt 文件的数量
#
# 用法：
#   ./count_txt.sh              # 统计当前目录
#   ./count_txt.sh ~/Documents  # 统计指定目录
#
# 退出码：
#   0  正常
#   1  参数不是一个存在的目录

set -euo pipefail

target="${1:-.}"

# 先确认目标存在且是目录，否则给个清楚的红错，别让 find 静默返回 0
if [ ! -d "$target" ]; then
    echo "错误: '$target' 不是一个目录" >&2
    exit 1
fi

# -type f     只要普通文件（排除 .txt 结尾的目录）
# -iname      忽略大小写，.TXT / .Txt 也算
# -print | wc -l  统计行数；文件名里带换行这种极端情况这里不管
count=$(find "$target" -type f -iname '*.txt' -print | wc -l)

echo "目录: $target"
echo ".txt 文件数量: $count"
