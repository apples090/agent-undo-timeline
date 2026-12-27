#!/usr/bin/env python3
"""Agent Undo Timeline — snapshot before/after AI edits, roll back in one command.
Zero dependencies, Python 3.8+ stdlib only.
Features: timeline snapshots, one-click rollback, auto-verify (hash/blob/
rollback-result checks), iOS-style HTML timeline UI.
"""
import argparse, hashlib, html, json, os, shutil, signal, subprocess, sys, time, webbrowser
from pathlib import Path

STORE = ".agent-undo"
IGNORE = {STORE, ".git", "__pycache__", "node_modules", ".venv", "venv"}

# ---------- pretty CLI ----------
COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
def c(code, s): return f"\033[{code}m{s}\033[0m" if COLOR else s
def bold(s): return c("1", s)
def dim(s): return c("2", s)
def green(s): return c("32", s)
def red(s): return c("31", s)
def yellow(s): return c("33", s)
def cyan(s): return c("36", s)
OK, BAD, WARN = "✓", "✗", "⚠"
def banner(title):
    print(bold(cyan(f"╭─ {title}")))
def footer(msg=""):
    print(bold(cyan("╰─")) + (f" {msg}" if msg else ""))

# ---------- store ----------
def root(p="."):
    p = Path(p).resolve()
    for d in [p, *p.parents]:
        if (d / STORE).is_dir():
            return d
    return p

def store(r): return r / STORE
def meta_file(r): return store(r) / "timeline.json"

def load(r):
    f = meta_file(r)
    return json.loads(f.read_text()) if f.exists() else {"snapshots": []}

def save(r, data):
    store(r).mkdir(exist_ok=True)
    meta_file(r).write_text(json.dumps(data, ensure_ascii=False, indent=2))

def files(r):
    out = []
    for dirpath, dirs, names in os.walk(r):
        dirs[:] = [d for d in dirs if d not in IGNORE]
        for n in names:
            p = Path(dirpath) / n
            out.append(p.relative_to(r).as_posix())
    return sorted(out)

def digest(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

# ---------- verify (自动复核) ----------
def verify_snapshot(r, snap, check_worktree=False):
    """Check blob integrity for a snapshot; optionally worktree == snapshot.
    Returns (passed, [ (ok, message), ... ])."""
    blobs = store(r) / "blobs"
    results = []
    for rel, d in sorted(snap["files"].items()):
        blob = blobs / d
        if not blob.exists():
            results.append((False, f"blob missing: {rel} ({d[:12]}…)"))
        elif digest(blob) != d:
            results.append((False, f"blob corrupted: {rel} (hash mismatch)"))
    if not results:
        results.append((True, f"blobs intact: {len(snap['files'])} files"))
    if check_worktree:
        now = {rel: digest(r / rel) for rel in files(r)}
        old = snap["files"]
        diffs = []
        for rel in sorted(set(now) | set(old)):
            if rel not in old: diffs.append(f"extra file: {rel}")
            elif rel not in now: diffs.append(f"missing file: {rel}")
            elif now[rel] != old[rel]: diffs.append(f"content differs: {rel}")
        if diffs:
            results += [(False, m) for m in diffs]
        else:
            results.append((True, f"worktree matches snapshot exactly ({len(old)} files)"))
    return all(ok for ok, _ in results), results

def print_verify(title, passed, results):
    banner(f"🔍 复核 Verify — {title}")
    for ok, msg in results:
        print(f"│  {green(OK) if ok else red(BAD)}  {msg if ok else red(msg)}")
    print(f"│  {green('复核通过 PASS') if passed else red('复核失败 FAIL')}")
    footer()
    return passed

def auto_verify(r, snap, check_worktree=False, enabled=True):
    if not enabled:
        print(dim(f"  {WARN} verify skipped (--no-verify)"))
        return True
    passed, results = verify_snapshot(r, snap, check_worktree)
    return print_verify(f"{snap['id']} [{snap['label']}]", passed, results)

# ---------- commands ----------
def cmd_init(args):
    r = Path(args.path).resolve()
    (r / STORE / "blobs").mkdir(parents=True, exist_ok=True)
    if not meta_file(r).exists():
        save(r, {"snapshots": []})
    print(f"{green(OK)} Initialized Agent Undo Timeline in {r}/{STORE}")
    sid = snapshot(r, args.label or "init")
    auto_verify(r, load(r)["snapshots"][-1], check_worktree=True,
                enabled=not args.no_verify)
    return sid

def snapshot(r, label):
    data = load(r)
    blobs = store(r) / "blobs"; blobs.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for rel in files(r):
        d = digest(r / rel)
        manifest[rel] = d
        dst = blobs / d
        if not dst.exists():
            shutil.copy2(r / rel, dst)
    sid = f"{int(time.time())}-{len(data['snapshots'])+1:04d}"
    entry = {"id": sid, "label": label, "time": time.strftime("%Y-%m-%d %H:%M:%S"),
             "files": manifest}
    data["snapshots"].append(entry); save(r, data)
    print(f"{cyan('●')} Snapshot {bold(sid)}  [{label}]  {dim(str(len(manifest)) + ' files')}")
    return sid

def cmd_snapshot(args):
    r = root(args.path)
    sid = snapshot(r, args.label or "manual")
    auto_verify(r, load(r)["snapshots"][-1], check_worktree=True,
                enabled=not args.no_verify)
    return sid

def cmd_list(args):
    r = root(args.path); data = load(r)
    if not data["snapshots"]:
        print("No snapshots yet. Run: agent-undo init"); return
    banner("🕐 Timeline")
    rows = [(str(i), s["id"], s["time"], s["label"], f"{len(s['files'])} files")
            for i, s in enumerate(data["snapshots"])]
    w = [max(len(row[j]) for row in rows) for j in range(5)]
    for row in rows:
        print("│  " + "  ".join([
            cyan(row[0].rjust(w[0])), row[1].ljust(w[1]), dim(row[2]),
            bold(f"[{row[3]}]".ljust(w[3] + 2)), dim(row[4])]))
    footer(f"{len(rows)} snapshots")

def find(data, ref):
    snaps = data["snapshots"]
    if ref is None or ref in ("last", "-1"):
        return snaps[-1]
    if ref.isdigit() and int(ref) < len(snaps):
        return snaps[int(ref)]
    for s in snaps:
        if s["id"] == ref or s["label"] == ref:
            return s
    sys.exit(f"Snapshot not found: {ref}")

def cmd_diff(args):
    r = root(args.path); data = load(r); s = find(data, args.ref)
    now = {rel: digest(r / rel) for rel in files(r)}
    old = s["files"]
    banner(f"⇄ Diff vs {s['id']} [{s['label']}]")
    n = 0
    for rel in sorted(set(now) | set(old)):
        if rel not in old: print(f"│  {green('+ added   ')} {rel}"); n += 1
        elif rel not in now: print(f"│  {red('- deleted ')} {rel}"); n += 1
        elif now[rel] != old[rel]: print(f"│  {yellow('~ modified')} {rel}"); n += 1
    if n == 0: print(f"│  {green(OK)} no changes")
    footer(f"{n} changed")

def cmd_rollback(args):
    r = root(args.path); data = load(r); s = find(data, args.ref)
    if not args.no_verify:
        # 复核目标快照 blob 完整性，坏了就不回滚
        passed, results = verify_snapshot(r, s)
        if not print_verify(f"pre-rollback {s['id']}", passed, results):
            sys.exit(red(f"{BAD} Rollback aborted: target snapshot failed verify."))
    if not args.no_safety:
        snapshot(r, f"before-rollback-to-{s['id']}")
        data = load(r)
    blobs = store(r) / "blobs"
    for rel in files(r):
        if rel not in s["files"]:
            (r / rel).unlink(); print(f"  {red('- removed ')} {rel}")
    for rel, d in s["files"].items():
        dst = r / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or digest(dst) != d:
            shutil.copy2(blobs / d, dst); print(f"  {yellow('~ restored')} {rel}")
    print(f"{green(OK)} Rolled back to {bold(s['id'])} [{s['label']}] ({s['time']})")
    # 回滚后自动复核：工作区与目标快照逐文件比对
    passed = auto_verify(r, s, check_worktree=True, enabled=not args.no_verify)
    if not passed:
        sys.exit(red(f"{BAD} Rollback done but verify FAILED — see above."))

def cmd_verify(args):
    r = root(args.path); data = load(r)
    if args.ref == "all":
        all_pass = True
        for s in data["snapshots"]:
            passed, results = verify_snapshot(r, s)
            all_pass &= print_verify(f"{s['id']} [{s['label']}]", passed, results)
        sys.exit(0 if all_pass else 1)
    s = find(data, args.ref)
    passed, results = verify_snapshot(r, s, check_worktree=args.worktree)
    ok = print_verify(f"{s['id']} [{s['label']}]", passed, results)
    sys.exit(0 if ok else 1)

def cmd_run(args):
    """Snapshot, run a command (e.g. an AI agent), snapshot, auto-verify."""
    r = root(args.path)
    if not (r / STORE).is_dir():
        cmd_init(argparse.Namespace(path=str(r), label="init",
                                    no_verify=args.no_verify))
    snapshot(r, args.label or "before-run")
    print(f"{cyan('$')} {' '.join(args.command)}")
    rc = subprocess.call(args.command, cwd=r)
    snapshot(r, (args.label or "run") + "-after")
    print(f"Command exited {rc}.")
    # 自动复核：after 快照 blob 完整 + 与工作区一致
    passed = auto_verify(r, load(r)["snapshots"][-1], check_worktree=True,
                         enabled=not args.no_verify)
    if not passed:
        print(red(f"{BAD} Post-run verify FAILED — snapshot may be incomplete."))
    print(dim("Undo with: agent-undo rollback 0  (see list)"))
    sys.exit(rc if rc else (0 if passed else 1))

# ---------- self-loop (自循环) ----------
def cmd_loop(args):
    """Self-loop: watch files, auto-snapshot + auto-verify on change."""
    # 后台启动时 SIGINT 可能被 shell 忽略，显式恢复，保证 Ctrl+C/信号能停
    signal.signal(signal.SIGINT, signal.default_int_handler)
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except Exception:
        pass
    r = root(args.path)
    if not (r / STORE).is_dir():
        cmd_init(argparse.Namespace(path=str(r), label="init",
                                    no_verify=args.no_verify))
    def state():
        return {rel: digest(r / rel) for rel in files(r)}
    banner(f"🔁 Self-loop 自循环 — every {args.interval}s"
           + (f", max {args.max_rounds} rounds" if args.max_rounds else "")
           + " · Ctrl+C to stop")
    last = state()
    print(f"│  {green(OK)} watching {len(last)} files in {r}")
    round_no = 0
    try:
        while True:
            if args.max_rounds and round_no >= args.max_rounds:
                print(f"│  {yellow(WARN)} max rounds reached ({args.max_rounds})")
                break
            time.sleep(args.interval)
            round_no += 1
            now = state()
            ts = time.strftime("%H:%M:%S")
            if now == last:
                print(dim(f"│  [{ts}] round {round_no} · no changes"))
                continue
            changed = [rel for rel in sorted(set(now) | set(last))
                       if now.get(rel) != last.get(rel)]
            print(f"│  [{ts}] round {round_no} · {yellow(str(len(changed)) + ' changed')}: "
                  + ", ".join(changed[:5])
                  + (f" …+{len(changed)-5}" if len(changed) > 5 else ""))
            snapshot(r, f"loop-{round_no}")
            # 巡检模式文件可能持续变化，复核 blob 完整性即可，
            # 不要求工作区与快照逐字一致（日志文件等会误报）
            passed = auto_verify(r, load(r)["snapshots"][-1],
                                 check_worktree=False,
                                 enabled=not args.no_verify)
            if not passed:
                print(red(f"│  {BAD} loop verify FAILED — stopping loop"))
                footer("stopped on verify failure")
                sys.exit(1)
            last = now
    except KeyboardInterrupt:
        print(f"\n│  {yellow(WARN)} Ctrl+C — stopping gracefully")
    footer(f"loop ended after {round_no} rounds · "
           f"{len(load(r)['snapshots'])} snapshots total")

# ---------- HTML UI ----------
def cmd_ui(args):
    r = root(args.path); data = load(r)
    snaps = data["snapshots"]
    # compute diff vs previous snapshot for each card
    cards = []
    for i, s in enumerate(snaps):
        prev = snaps[i - 1]["files"] if i else {}
        cur = s["files"]
        changes = []
        for rel in sorted(set(cur) | set(prev)):
            if rel not in prev: changes.append(("added", rel))
            elif rel not in cur: changes.append(("deleted", rel))
            elif cur[rel] != prev[rel]: changes.append(("modified", rel))
        passed, _ = verify_snapshot(r, s)
        cards.append({"i": i, "s": s, "changes": changes, "verified": passed})
    out = Path(args.output) if args.output else store(r) / "timeline.html"
    out.write_text(render_html(r, list(reversed(cards))), encoding="utf-8")
    print(f"{green(OK)} Timeline UI written: {out}")
    if not args.no_open:
        webbrowser.open(out.resolve().as_uri())

def render_html(r, cards):
    esc = html.escape
    items = []
    for card in cards:
        s, i = card["s"], card["i"]
        badge = ('<span class="badge ok">✓ verified</span>' if card["verified"]
                 else '<span class="badge bad">✗ verify failed</span>')
        ch = "".join(
            f'<li class="chg {kind}"><span class="sign">'
            f'{"+" if kind=="added" else "−" if kind=="deleted" else "~"}</span>'
            f'{esc(rel)}</li>' for kind, rel in card["changes"])
        ch = f'<ul class="changes">{ch}</ul>' if ch else \
            '<p class="none">No changes vs previous snapshot</p>'
        items.append(f"""
        <article class="card">
          <div class="dot"></div>
          <header>
            <div>
              <h2>{esc(s['label'])}</h2>
              <p class="meta">#{i} · {esc(s['id'])} · {esc(s['time'])} · {len(s['files'])} files</p>
            </div>{badge}
          </header>
          {ch}
          <footer>
            <code>python3 agent_undo.py rollback {i}</code>
            <button onclick="navigator.clipboard.writeText('python3 agent_undo.py rollback {i}');this.textContent='Copied ✓'">Copy rollback command</button>
          </footer>
        </article>""")
    body = "\n".join(items) or '<p class="none">No snapshots yet.</p>'
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agent Undo Timeline</title>
<style>
:root{{--bg:#f2f2f7;--card:#fff;--text:#1c1c1e;--muted:#8e8e93;--line:#e5e5ea;
--green:#34c759;--red:#ff3b30;--orange:#ff9500;--blue:#007aff;--code:#f2f2f7}}
@media(prefers-color-scheme:dark){{:root{{--bg:#000;--card:#1c1c1e;--text:#f2f2f7;
--muted:#98989f;--line:#38383a;--code:#2c2c2e}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);
font:16px/1.5 -apple-system,"SF Pro Text","Helvetica Neue",sans-serif;
padding:32px 16px 64px}}
main{{max-width:720px;margin:auto}}
h1{{font-size:34px;letter-spacing:-.02em;margin:0 0 4px}}
.sub{{color:var(--muted);margin:0 0 28px;word-break:break-all}}
.timeline{{position:relative;padding-left:28px}}
.timeline:before{{content:"";position:absolute;left:7px;top:8px;bottom:8px;
width:2px;background:var(--line);border-radius:2px}}
.card{{position:relative;background:var(--card);border-radius:20px;
padding:18px 20px;margin-bottom:16px;box-shadow:0 1px 3px rgba(0,0,0,.06)}}
.dot{{position:absolute;left:-27px;top:24px;width:14px;height:14px;border-radius:50%;
background:var(--blue);border:3px solid var(--bg)}}
header{{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}}
h2{{font-size:19px;margin:0;letter-spacing:-.01em}}
.meta{{color:var(--muted);font-size:13px;margin:2px 0 0}}
.badge{{font-size:12px;font-weight:600;padding:4px 10px;border-radius:999px;white-space:nowrap}}
.badge.ok{{color:var(--green);background:color-mix(in srgb,var(--green) 14%,transparent)}}
.badge.bad{{color:var(--red);background:color-mix(in srgb,var(--red) 14%,transparent)}}
.changes{{list-style:none;margin:14px 0 0;padding:0;font-size:14px;
font-family:ui-monospace,SFMono-Regular,Menlo,monospace}}
.chg{{padding:3px 8px;border-radius:8px;margin-bottom:2px;word-break:break-all}}
.chg .sign{{display:inline-block;width:18px;font-weight:700}}
.chg.added{{background:color-mix(in srgb,var(--green) 12%,transparent)}}
.chg.added .sign{{color:var(--green)}}
.chg.deleted{{background:color-mix(in srgb,var(--red) 12%,transparent);text-decoration:line-through}}
.chg.deleted .sign{{color:var(--red)}}
.chg.modified{{background:color-mix(in srgb,var(--orange) 14%,transparent)}}
.chg.modified .sign{{color:var(--orange)}}
.none{{color:var(--muted);font-size:14px;margin:12px 0 0}}
footer{{display:flex;gap:10px;align-items:center;margin-top:16px;flex-wrap:wrap}}
code{{background:var(--code);padding:6px 10px;border-radius:8px;font-size:13px;
font-family:ui-monospace,Menlo,monospace}}
button{{border:0;background:var(--blue);color:#fff;font:600 14px inherit;
padding:8px 16px;border-radius:999px;cursor:pointer}}
button:active{{opacity:.7}}
.note{{color:var(--muted);font-size:13px;text-align:center;margin-top:24px}}
</style></head><body><main>
<h1>🕐 Agent Undo Timeline</h1>
<p class="sub">{esc(str(r))} · {len(cards)} snapshots · newest first</p>
<div class="timeline">{body}</div>
<p class="note">Static preview — rollback runs via CLI (copy the command on a card).<br>
静态预览 — 回滚通过 CLI 执行（点卡片按钮复制命令）。</p>
</main></body></html>"""

def main():
    ap = argparse.ArgumentParser(prog="agent-undo",
        description="Snapshot before/after AI edits. Roll back in one command. "
                    "Auto-verifies every snapshot and rollback.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    def add(name, fn, help_):
        p = sub.add_parser(name, help=help_)
        p.add_argument("--path", default=".")
        p.set_defaults(fn=fn)
        return p
    for name, fn, help_ in [("init", cmd_init, "init + first snapshot"),
                            ("snapshot", cmd_snapshot, "take a snapshot")]:
        p = add(name, fn, help_)
        p.add_argument("label", nargs="?", default=None)
        p.add_argument("--no-verify", action="store_true", help="skip auto-verify")
    add("list", cmd_list, "show timeline")
    p = add("diff", cmd_diff, "diff vs a snapshot")
    p.add_argument("ref", nargs="?", default="last", help="index, id, label, or 'last'")
    p = add("rollback", cmd_rollback, "restore a snapshot (auto-verified)")
    p.add_argument("ref", nargs="?", default="last", help="index, id, label, or 'last'")
    p.add_argument("--no-safety", action="store_true", help="skip auto safety snapshot")
    p.add_argument("--no-verify", action="store_true", help="skip auto-verify")
    p = add("verify", cmd_verify, "verify snapshot blobs / worktree (复核)")
    p.add_argument("ref", nargs="?", default="last",
                   help="index, id, label, 'last', or 'all'")
    p.add_argument("--worktree", action="store_true",
                   help="also check worktree matches snapshot exactly")
    p = add("ui", cmd_ui, "generate iOS-style HTML timeline")
    p.add_argument("-o", "--output", default=None, help="output HTML path")
    p.add_argument("--no-open", action="store_true", help="don't open browser")
    p = add("loop", cmd_loop, "self-loop: watch, auto-snapshot + auto-verify on change (自循环)")
    p.add_argument("--interval", type=float, default=5.0,
                   help="seconds between checks (default 5)")
    p.add_argument("--max-rounds", type=int, default=0,
                   help="stop after N rounds (0 = unlimited)")
    p.add_argument("--no-verify", action="store_true", help="skip auto-verify")
    p = add("run", cmd_run, "snapshot, run command, snapshot, auto-verify")
    p.add_argument("--label", default=None)
    p.add_argument("--no-verify", action="store_true", help="skip auto-verify")
    p.add_argument("command", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    if getattr(args, "command", None) and args.command[:1] == ["--"]:
        args.command = args.command[1:]
    args.fn(args)

if __name__ == "__main__":
    main()
