# Agent Undo Timeline

**AI 改坏了文件？一键回滚。** / **AI broke your files? Undo it in one command.**

Zero-dependency Python CLI that snapshots your project before and after an AI
agent edits files or runs commands, keeps a timeline, and rolls back to any
point. Content-addressed blobs (SHA-256) mean unchanged files cost nothing.

零依赖 Python CLI：AI 改文件/跑命令前后自动快照，保留时间线，任意点一键
回滚。内容寻址存储（SHA-256），未改动文件不占空间。

## Quick start / 快速开始

```bash
# init + first snapshot / 初始化并打第一个快照
python3 agent_undo.py init

# wrap any AI/agent command: snapshot -> run -> snapshot
# 包裹任意 AI 命令：快照 -> 运行 -> 快照
python3 agent_undo.py run --label "claude-fix" -- claude -p "fix the bug"

# manual snapshot / 手动快照
python3 agent_undo.py snapshot "before-refactor"

# timeline / 时间线
python3 agent_undo.py list

# what changed vs a snapshot / 对比差异
python3 agent_undo.py diff 0

# roll back (auto safety snapshot first) / 回滚（先自动安全快照）
python3 agent_undo.py rollback 0
python3 agent_undo.py rollback before-refactor
python3 agent_undo.py rollback last

# verify integrity / 复核完整性
python3 agent_undo.py verify last --worktree
python3 agent_undo.py verify all

# iOS-style HTML timeline UI / 生成时间线界面
python3 agent_undo.py ui

# self-loop: watch + auto-snapshot + auto-verify on change
# 自循环：自己循环巡检，文件一变自动快照+复核，Ctrl+C 停止
python3 agent_undo.py loop --interval 5
python3 agent_undo.py loop --interval 2 --max-rounds 100
```

## Why / 为什么

AI agents edit fast and sometimes wrong. Git only helps if you committed.
Agent Undo Timeline snapshots *everything* (tracked or not) in milliseconds,
so "undo what the agent just did" is always one command — and the rollback
itself is snapshotted, so you can undo the undo.

AI 改得快，也会改错。Git 只救已提交的。这里全文件快照毫秒级完成，
「撤销 AI 刚才干的」永远一条命令；回滚本身也先快照，撤销还能再撤销。

## How it works / 原理

- `.agent-undo/blobs/<sha256>` — content-addressed file store
- `.agent-undo/timeline.json` — snapshot manifests (label, time, file hashes)
- Ignores `.git`, `node_modules`, `.venv`, `__pycache__`, itself
- Python 3.8+ stdlib only, single file

## Commands / 命令

| Command | Description |
|---|---|
| `init [label]` | Init + first snapshot / 初始化 |
| `snapshot [label]` | Take snapshot / 快照 |
| `run [--label X] -- <cmd>` | Snapshot, run, snapshot / 包裹命令 |
| `list` | Show timeline / 时间线 |
| `diff [ref]` | Diff vs snapshot / 差异 |
| `rollback [ref]` | Restore snapshot / 回滚 |
| `verify [ref\|all] [--worktree]` | Verify blobs / worktree / 复核完整性 |
| `ui [-o out.html] [--no-open]` | iOS-style HTML timeline / 时间线界面 |
| `loop [--interval S] [--max-rounds N]` | Self-loop watch / 自循环巡检 |

`ref` = index (`0`), snapshot id, label, or `last`.

## Auto-verify / 自动复核

Every `init` / `snapshot` / `run` / `rollback` / `loop` auto-verifies:
blob hashes match the manifest, and after rollback the worktree is compared
file-by-file against the target snapshot. Rollback aborts if the target
snapshot fails verify. Add `--no-verify` to skip.

每次快照/运行/回滚/自循环后自动复核：blob 哈希与清单一致、回滚后工作区
与目标快照逐文件比对；目标快照复核不过则中止回滚。`--no-verify` 可跳过。

## Self-loop / 自循环

`loop` keeps running on its own: checks every `--interval` seconds
(default 5), and whenever files change it auto-snapshots and auto-verifies.
`--max-rounds` caps the rounds; Ctrl+C stops gracefully. Verify failure
stops the loop immediately.

`loop` 自己循环运行：每 `--interval` 秒（默认 5）巡检，文件一变自动
快照+复核；`--max-rounds` 限轮次防无限，Ctrl+C 优雅停止，
复核失败立即停。

## Timeline UI / 时间线界面

`ui` generates a single-file iOS-style HTML timeline (light/dark auto,
snapshot cards, diff highlighting, verified badges, copy-rollback-command
buttons). Static preview — rollback itself runs via CLI.

`ui` 生成单文件 iOS 风格 HTML 时间线（深浅色自动、快照卡片、diff 高亮、
复核徽章、复制回滚命令按钮）。静态预览，回滚通过 CLI 执行。

## License

MIT
