# 按场景查阅

## 文本和日志

```bash
ctx read README.md
ctx read app.log --bytes 2048
ctx expand ID --grep 'ECONNREFUSED' -C 1
ctx read app.log --lines 250:260
```

默认阅读、ctx cat 和 ctx filter 对超预算输出尝试折叠连续同文时间戳日志。计数包含展示的首尾两行。精准展开基于完整缓存，按行读取返回当前原文，无自动去重。持续流先取有限样本。预览不会自动脱敏。

## 搜索和源码

```bash
ctx ls src && ctx rg -n 'fn run' src
ctx read src/main.rs --symbol run --deps 1
ctx read src/main.rs --lines 100:120
ctx outline src/Model.jl
ctx read src/Model.jl --symbol Model.energy --deps 1
```

同文件依赖按名称静态匹配，跨文件调用需另行搜索。系统版语法树支持 Python、JS/JSX、TS/TSX、Rust 和 Julia，其他 UTF-8 文件可按行读取。

## Git 和缓存

```bash
ctx git -C . status --short
ctx git -C . reflog -n 10 --date=iso
ctx git diff -- src
ctx expand ID --file src/main.rs --grep 'run' -C 2
```

用实际预览 ID 替换 ID。目录计数、提交标题和重复动作折叠都可能遗漏细节。需要精确时间时展开原始记录。路径格式不匹配时去掉文件筛选。缓存不会保存 stderr。

## 管道

```bash
set -o pipefail
find src -type f | sort | ctx filter --bytes 2048
```

把过滤放在排序之后，避免排序对象混入预览提示。过滤器不知道上游的敏感路径，不能用于秘密。如果结果将交给脚本解析，整条管道使用原生命令。

## 统计

`ctx stats --days 7 --commands` 按上海自然日查看本账号。净减已扣除关联展开，可能为负。完整和精准展开率分别按缓存 ID 去重，两项会重叠。关注负收益、分位耗时、超限和缓存剩余量。默认轻量估算或分段抽样，评测时可在被测命令前加 `CTX_TOKEN_MODE=exact` 进行完整分词。超过 64 MiB 仅按前段估算。管道仅记 filter，未包装命令不计。token 估算不能直接换算为实际账单。可用 `CTX_NO_STATS=1` 停记，原文缓存独立生效。

## 批量编辑

```bash
ctx replace a.md b.md --from '旧术语' --to '新术语' --expect 4
ctx replace note.md --regex '^\\tag\{(\d+)\}$' --to '\qquad ($1)' --expect 21
ctx swap a.md b.md --word n t
printf '%s\n' '新标题' | ctx edit note.md --lines 1:1 --stdin
```

以上均预览。核对后重复命令并加 `--apply`。用预览中的原始哈希按文件顺序追加 `--check-hash SHA256`，不含 sha256= 前缀。--expect 校验整个批次的命中总数，行编辑按被替换的原行数计。只有 edit --lines 会在 stdin 为空时移除指定行。多文件逐个提交，失败时检查回滚提示。仅在可信目录使用，不处理凭据。

## 追加和插入

```bash
printf '%s\n' '补充说明' | ctx append note.md --stdin
printf '%s\n' '## 小结' | ctx insert note.md --before-match '^## 参考文献$' --stdin
printf '%s\n' '新增内容' | ctx insert note.md --after 30 --stdin
```

仅支持单个已有文本文件。--before 和 --after 接受从 1 开始的行号。--before-match 和 --after-match 按行查找正则，必须恰好命中一行。--after-match 插在匹配行之后，不推断函数或章节结尾。预览确认后按上节方法携带原文哈希并加 --apply。空输入会报错。
