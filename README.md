<div align="center">

# ⏪ Agent Undo Timeline

### AI 改坏了文件？一条命令，时光倒流。
### AI broke your files? One command. Time travel.

**给 AI Agent 装上 Ctrl+Z 的单文件神器 — 快照 · 时间线 · 一键回滚 · 自动复核 · 自循环守护**

**The Ctrl+Z your AI agent never had — snapshots, timeline, one-click rollback, auto-verify, self-loop guard.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-ZERO-brightgreen)](#)
[![Single File](https://img.shields.io/badge/single%20file-1%20script-orange)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-ff69b4.svg)](#)

⭐ **如果它救过你一次，给个 Star，就是对它最好的回报。**
⭐ **If it saves you once, a Star is the best thank-you.**

</div>

---

## 😱 痛点 / The Pain

> 你让 AI「修个小 bug」。它自信满满改了 14 个文件，删了 2 个，项目直接跑不起来。
> 你没 commit。Git 救不了你。你只能对着屏幕发呆，祈祷自己还记得原来长什么样。

> You asked the AI to "fix a small bug". It confidently edited 14 files, deleted 2, and the project won't even start.
> You never committed. Git can't save you. You're left staring at the screen, praying you remember what it used to look like.

**Agent Undo Timeline 就是为这一刻而生的。** AI 动手前先快照，动手后再快照，改坏了？`rollback` 一条命令，整个项目瞬间回到动手之前——连被删的文件都复活。

**Agent Undo Timeline was built for exactly that moment.** Snapshot before the agent touches anything, snapshot after, and if it goes wrong: one `rollback` and the whole project is back — deleted files included.

## ⚡ 30 秒上手 / 30-Second Quick Start

```bash
# 1. 初始化 + 第一个快照 / init + first snapshot
python3 agent_undo.py init

# 2. 包裹任意 AI 命令：快照 → 运行 → 快照（全自动！）
#    wrap ANY agent command: snapshot -> run -> snapshot (fully automatic!)
python3 agent_undo.py run --label "claude-fix" -- claude -p "fix the bug"

# 3. AI 改坏了？时光倒流 / agent broke it? rewind time
python3 agent_undo.py rollback last
```

就这么简单。**不用学新概念，不用装任何依赖，一个 Python 文件，拷走就能用。**

That's it. **No new concepts, zero dependencies, one Python file — copy it anywhere and go.**

## 🔥 杀手级功能 / Killer Features

| | 功能 / Feature | 为什么爽 / Why it rocks |
|---|---|---|
| 📸 | **全文件快照 Snapshot everything** | 不管 Git 追踪没追踪，全部快照；SHA-256 内容寻址，未改动文件零占用 / Tracked or not, everything is captured; content-addressed blobs mean unchanged files cost nothing |
| ⏪ | **一键回滚 One-command rollback** | 按编号、标签或 `last` 回滚；回滚前自动安全快照——**撤销还能再撤销** / Roll back by index, label, or `last`; a safety snapshot is taken first, so **you can undo the undo** |
| 🤖 | **run 包裹 Run wrapper** | 任意 AI/脚本命令前后自动快照，改了什么一目了然 / Wrap any agent or script; before/after snapshots are automatic |
| 🔍 | **自动复核 Auto-verify** | 每次快照/回滚后自动验哈希、逐文件比对；数据损坏直接拦截回滚，绝不把你送进坏状态 / Hashes verified after every operation; corrupted snapshots block rollback instead of restoring garbage |
| 🔁 | **自循环守护 Self-loop guard** | `loop` 自己循环巡检，文件一变自动快照+复核，像个不睡觉的守夜人 / `loop` watches on its own — any change triggers snapshot + verify, like a guard who never sleeps |
| 🎨 | **iOS 风时间线 UI Timeline UI** | 一条命令生成深浅色自适应 HTML 时间线，快照卡片 + diff 高亮 + 复核徽章 / One command generates a beautiful light/dark HTML timeline with diff highlighting and verified badges |
| 🪶 | **零依赖单文件 Zero-dep single file** | Python 3.8+ 标准库 only，没有 pip install，没有 node_modules 黑洞 / Stdlib only. No pip install. No dependency hell. |

## 🆚 对比 / vs The Alternatives

| | ⏪ Agent Undo Timeline | `git stash` / commit | 手动备份文件夹 |
|---|---|---|---|
| 没 commit 的文件能救吗 / Saves uncommitted work | ✅ 全部文件 / everything | ❌ 只救已追踪 / tracked only | ⚠️ 看你记不记得拷 / if you remembered |
| AI 命令前后自动快照 / Auto before/after agent runs | ✅ `run` 包裹 / built-in | ❌ 手动 / manual | ❌ 手动 / manual |
| 被删文件复活 / Resurrects deleted files | ✅ | ⚠️ 仅已追踪 / tracked only | ⚠️ 备份里有才行 / if backed up |
| 回滚可再撤销 / Undo the undo | ✅ 自动安全快照 | ⚠️ 容易搞丢 / easy to lose | ❌ 覆盖即没 / overwritten = gone |
| 完整性复核 / Integrity verify | ✅ 自动哈希复核 | ❌ | ❌ |
| 持续守护 / Continuous guard | ✅ `loop` 自循环 | ❌ | ❌ |
| 占用空间 / Disk cost | 🪶 内容寻址去重 | 小 / small | 🐘 整份复制 / full copies |
| 上手成本 / Setup | 一个文件 / one file | 要懂 Git / learn Git | 拖文件夹 / drag & drop |

## 🧭 全部命令 / All Commands

```bash
python3 agent_undo.py init                       # 初始化 + 首个快照
python3 agent_undo.py snapshot "before-refactor" # 手动快照（带标签）
python3 agent_undo.py run --label "fix" -- <cmd> # 包裹命令自动快照
python3 agent_undo.py list                       # 看时间线
python3 agent_undo.py diff 0                     # 对比某个快照改了啥
python3 agent_undo.py rollback 0                 # 回滚到 0 号快照
python3 agent_undo.py rollback before-refactor   # 按标签回滚
python3 agent_undo.py rollback last              # 回滚到上一个
python3 agent_undo.py verify last --worktree     # 复核完整性
python3 agent_undo.py verify all                 # 复核全部快照
python3 agent_undo.py ui                         # 生成 iOS 风时间线界面
python3 agent_undo.py loop --interval 5          # 自循环守护（Ctrl+C 停）
python3 agent_undo.py loop --interval 2 --max-rounds 100
```

`ref` 可以是编号（`0`）、快照 ID、标签，或 `last`。加 `--no-verify` 可跳过自动复核。

`ref` = index (`0`), snapshot id, label, or `last`. Add `--no-verify` to skip auto-verify.

## 🔍 自动复核：不信任，验证 / Auto-Verify: Don't Trust, Verify

别的备份工具只管存，不管对不对。这里每次 `init` / `snapshot` / `run` / `rollback` / `loop` 后都自动复核：blob 哈希与清单逐一核对，回滚后工作区与目标快照逐文件比对。**目标快照复核不过，回滚直接中止**——宁可不动，也不把你送回一个坏掉的状态。

Other backup tools store and hope. Here, every operation auto-verifies: blob hashes against the manifest, and after rollback, the worktree file-by-file against the target. **If the target fails verify, rollback aborts** — better to do nothing than restore you into a broken state.

## 🔁 自循环：它自己会干活 / Self-Loop: It Works While You Don't

`loop` 启动后自己循环巡检：每 `--interval` 秒（默认 5）检查一次，文件一变立刻自动快照 + 自动复核，日志清清楚楚。`--max-rounds` 限轮次防无限，Ctrl+C 优雅停止，复核失败立即停并报警。开着它让 AI 放手改，你只管最后挑一个时间点。

Start `loop` and it guards on its own: checks every `--interval` seconds (default 5), and the moment files change it snapshots + verifies, with clean logs. `--max-rounds` caps it, Ctrl+C stops gracefully, verify failure stops it instantly. Let the agent go wild — you just pick the point in time you like.

## 🎨 时间线 UI / Timeline UI

`ui` 生成单文件 iOS 风格 HTML 时间线：深浅色自动跟随系统、快照卡片、diff 高亮（绿新增 / 红删除 / 橙修改）、✓ verified 复核徽章、一键复制回滚命令。静态预览，回滚通过 CLI 执行——好看，但不花哨到误事。

`ui` generates a single-file iOS-style HTML timeline: auto light/dark, snapshot cards, diff highlighting (green added / red deleted / orange modified), verified badges, copy-rollback-command buttons. Static preview; rollback runs via CLI — pretty, but never in the way.

## ⚙️ 原理 / How It Works

- `.agent-undo/blobs/<sha256>` — 内容寻址文件仓，相同内容只存一份 / content-addressed store, deduped by hash
- `.agent-undo/timeline.json` — 快照清单（标签、时间、文件哈希）/ snapshot manifests
- 自动忽略 `.git`、`node_modules`、`.venv`、`__pycache__` 和它自己 / ignores the usual noise
- Python 3.8+ 标准库，单文件，零依赖 / stdlib only, single file, zero dependencies

## ❓ FAQ

**Q: 会不会很占空间？/ Will it eat my disk?**
不会。内容寻址存储：没改的文件不重复存，改了一个文件就只多存那一个版本。/ No. Content-addressed: unchanged files are stored once; only changed versions cost space.

**Q: 和 Git 冲突吗？/ Does it fight with Git?**
完全不。它忽略 `.git`，和 Git 各干各的——Git 管历史，它管「AI 刚才干了啥」。/ Not at all. It ignores `.git` and complements it: Git owns history, this owns "what did the agent just do".

**Q: 回滚错了怎么办？/ Rolled back to the wrong point?**
回滚前会自动打安全快照，再 `rollback` 回去就行。撤销可以再撤销。/ A safety snapshot is taken before every rollback. Just roll back again. Undo the undo.

**Q: 数据损坏了会怎样？/ What if data gets corrupted?**
自动复核会发现哈希对不上，并拦截回滚、明确报错，绝不静默恢复坏数据。/ Auto-verify catches hash mismatches, blocks the rollback, and tells you exactly what's wrong. No silent corruption.

**Q: 支持哪些 AI 工具？/ Which AI tools does it work with?**
全部。`run -- <任意命令>` 包裹就行，Claude Code、Codex、自己的脚本都行；或者开 `loop` 守护，什么都不用管。/ All of them. Wrap anything with `run -- <cmd>`, or just run `loop` and forget about it.

**Q: 需要装什么？/ What do I need to install?**
什么都不用。Python 3.8+，一个文件。/ Nothing. Python 3.8+, one file.

## ⭐ Star 一下 / Star It

如果这个小工具让你在 AI 改崩项目时少骂了一句脏话，点个 Star ⭐，让更多被 AI「自信重构」伤害过的人找到它。

If this little tool ever saves you from an agent's confident refactor, drop a Star ⭐ so the next victim finds it faster.

## License

MIT — 随便用，随便改，救人一命胜造七级浮屠。/ Use it, fork it, save someone's afternoon.
