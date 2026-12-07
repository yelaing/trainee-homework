# 第 1 周 · 命令行与 Git

截止：2026-12-09 23:59（北京时间）

## 要交什么

一个 shell 脚本：统计某个文件夹里有多少个 `.txt` 文件。

- 脚本文件放在这里，比如 `count_txt.sh`
- 在下面写清楚怎么运行、运行结果是什么

## 我的说明

### 做了什么

`count_txt.sh`：统计指定目录（含所有子目录）下 `.txt` 文件的数量。

核心就一句：

```bash
count=$(find "$target" -type f -iname '*.txt' -print | wc -l)
```

用 `find` 是因为它天然递归，能拿到子目录里的文件；`-type f` 只算普通文件；`-iname` 忽略大小写，所以 `.TXT` 也算。

### 怎么运行

```bash
chmod +x count_txt.sh
./count_txt.sh              # 统计当前目录
./count_txt.sh ~/Documents  # 统计指定目录
```

### 运行结果

```bash
$ mkdir -p /tmp/t && touch /tmp/t/{a,b,c}.txt /tmp/t/d.md /tmp/t/E.TXT
$ ./count_txt.sh /tmp/t
目录: /tmp/t
.txt 文件数量: 4
```

4 个是对的：`a.txt`、`b.txt`、`c.txt`、`E.TXT`。`d.md` 不算，大写 `.TXT` 也算。

路径不存在的时候：

```bash
$ ./count_txt.sh /nope
错误: '/nope' 不是一个目录
$ echo $?
1
```

### 遇到的问题

**1. 一开始用的是 `ls *.txt | wc -l`**

只能数当前目录，子目录里的文件数不到；而且目录里一个 txt 都没有时，`ls` 自己会报错，输出还混进了错误信息。换成 `find` 就没这些问题。

**2. `find` 不加 `-type f` 会把目录算进去**

如果目录里有个叫 `note.txt` 的**目录**，它也会被 `-name '*.txt'` 匹配到。加上 `-type f` 才只算普通文件。

**3. 忘了 `chmod +x`**

直接 `./count_txt.sh` 报 `Permission denied`。脚本文件新建的时候默认没有执行位。

**4. 路径不存在时脚本静默返回 0**

`find` 对不存在的路径只往 stderr 打一行错误，`wc -l` 照样输出 `0`，看起来就像"这个目录里没有 txt 文件"——这是个很坑的假成功。所以在前面加了一层判断：

```bash
if [ ! -d "$target" ]; then
    echo "错误: '$target' 不是一个目录" >&2
    exit 1
fi
```

**5. `set -euo pipefail` 里的 `-o pipefail` 是干什么的**

默认情况下，管道的退出码只看**最后一个命令**。所以 `find ... | wc -l` 里就算 `find` 挂了，`wc` 正常输出 0，整条管道还是算成功。加上 `pipefail` 之后，管道里任意一环失败，整体就算失败，`set -e` 才能真的拦住。

### 其他

文件末尾多一个换行、参数用 `${1:-.}` 给了个默认值（不给参数就统计当前目录），这两条是照 MIT 那节课里 shell 脚本的写法。
