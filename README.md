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

`ref` = index (`0`), snapshot id, label, or `last`.

## License

MIT
