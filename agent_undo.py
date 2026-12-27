#!/usr/bin/env python3
"""Agent Undo Timeline — snapshot before/after AI edits, roll back in one command.
Zero dependencies, Python 3.8+ stdlib only.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

STORE = ".agent-undo"
IGNORE = {STORE, ".git", "__pycache__", "node_modules", ".venv", "venv"}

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

def cmd_init(args):
    r = Path(args.path).resolve()
    (r / STORE / "blobs").mkdir(parents=True, exist_ok=True)
    if not meta_file(r).exists():
        save(r, {"snapshots": []})
    print(f"Initialized Agent Undo Timeline in {r}/{STORE}")
    return snapshot(r, args.label or "init")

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
    print(f"Snapshot {sid}  [{label}]  {len(manifest)} files")
    return sid

def cmd_snapshot(args):
    return snapshot(root(args.path), args.label or "manual")

def cmd_list(args):
    r = root(args.path); data = load(r)
    if not data["snapshots"]:
        print("No snapshots yet. Run: agent-undo init"); return
    for i, s in enumerate(data["snapshots"]):
        print(f"{i}  {s['id']}  {s['time']}  [{s['label']}]  {len(s['files'])} files")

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
    for rel in sorted(set(now) | set(old)):
        if rel not in old: print(f"+ added    {rel}")
        elif rel not in now: print(f"- deleted  {rel}")
        elif now[rel] != old[rel]: print(f"~ modified {rel}")
    print(f"(vs snapshot {s['id']} [{s['label']}])")

def cmd_rollback(args):
    r = root(args.path); data = load(r); s = find(data, args.ref)
    if not args.no_safety:
        snapshot(r, f"before-rollback-to-{s['id']}")
        data = load(r)
    blobs = store(r) / "blobs"
    # remove files not in snapshot
    for rel in files(r):
        if rel not in s["files"]:
            (r / rel).unlink(); print(f"- removed {rel}")
    for rel, d in s["files"].items():
        dst = r / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or digest(dst) != d:
            shutil.copy2(blobs / d, dst); print(f"~ restored {rel}")
    print(f"Rolled back to {s['id']} [{s['label']}] ({s['time']})")

def cmd_run(args):
    """Snapshot, run a command (e.g. an AI agent), snapshot again."""
    r = root(args.path)
    if not (r / STORE).is_dir():
        cmd_init(argparse.Namespace(path=str(r), label="init"))
    snapshot(r, args.label or "before-run")
    print(f"$ {' '.join(args.command)}")
    rc = subprocess.call(args.command, cwd=r)
    snapshot(r, (args.label or "run") + "-after")
    print(f"Command exited {rc}. Undo with: agent-undo rollback last~  (see list)")
    sys.exit(rc)

def main():
    ap = argparse.ArgumentParser(prog="agent-undo",
        description="Snapshot before/after AI edits. Roll back in one command.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn, help_ in [
        ("init", cmd_init, "init + first snapshot"),
        ("snapshot", cmd_snapshot, "take a snapshot"),
        ("list", cmd_list, "show timeline"),
        ("diff", cmd_diff, "diff vs a snapshot"),
        ("rollback", cmd_rollback, "restore a snapshot"),
    ]:
        p = sub.add_parser(name, help=help_)
        p.add_argument("--path", default=".")
        p.add_argument("label", nargs="?", default=None) if name in ("init", "snapshot") else None
        if name in ("diff", "rollback"):
            p.add_argument("ref", nargs="?", default="last",
                           help="index, id, label, or 'last'")
        if name == "rollback":
            p.add_argument("--no-safety", action="store_true",
                           help="skip auto safety snapshot")
        p.set_defaults(fn=fn)
    p = sub.add_parser("run", help="snapshot, run command, snapshot")
    p.add_argument("--path", default="."); p.add_argument("--label", default=None)
    p.add_argument("command", nargs=argparse.REMAINDER)
    p.set_defaults(fn=cmd_run)
    args = ap.parse_args()
    if getattr(args, "command", None) and args.command[:1] == ["--"]:
        args.command = args.command[1:]
    args.fn(args)

if __name__ == "__main__":
    main()
