#!/usr/bin/env python3
"""applog.py: workspace setup and application log for job-application-autopilot.

Standard library only. The log is a Markdown table so humans and agents can both read it.

Usage:
  applog.py init     <career-folder> [--profile SLUG --person NAME --profession P]
  applog.py profiles <career-folder>
  applog.py ready    <career-folder> [--profile SLUG]
  applog.py check  --log LOG --company C --role R [--url U]
  applog.py add    --log LOG --company C --role R [--location L] [--source S]
                   [--cv FILE] [--status Applied] [--notes N] [--url U] [--date YYYY-MM-DD] [--force]
  applog.py status --log LOG --company C --role R --status S [--notes N]
  applog.py stats  --log LOG [--since YYYY-MM-DD]

LOG may be the log file or the career folder (then applications/application-log.md is used).
With several profiles, add --profile SLUG to check, add, status and stats.
Duplicates are also looked for in the other profiles of the same person.
Exit codes: check returns 1 when a likely duplicate exists, add returns 1 when it refuses a duplicate,
ready returns 1 when setup is incomplete, 2 means the profile is missing or ambiguous.
"""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

COLUMNS = ["Date", "Company", "Role", "Location", "Source", "CV", "Status", "Notes", "URL"]
HEADER = "| " + " | ".join(COLUMNS) + " |\n" + "|" + "---|" * len(COLUMNS) + "\n"
LOG_REL = Path("applications") / "application-log.md"
REQUIRED = {
    "master.md": ["Profession", "Name on documents", "Email for applications"],
    "answers.md": ["Target titles", "Target countries / cities / remote", "Needs visa sponsorship", "Autonomy"],
}
POSITIVE = {"interview", "offer", "action needed", "assessment", "call"}
COMPANY_SUFFIXES = r"\b(inc|ltd|limited|llc|gmbh|bv|b\.v|ag|sa|plc|group|corp|corporation|co|technologies|technology)\b"
STOP_WORDS = {"the", "a", "an", "and", "of", "for", "to", "in", "at", "with", "m", "f", "d", "x", "w", "remote", "hybrid"}


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def fail(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def profile_dirs(root):
    base = root / "profiles"
    return sorted(d for d in base.iterdir() if d.is_dir() and not d.name.startswith(".")) if base.is_dir() else []


def profile_meta(ws):
    f = ws / "profile.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def workspace(folder, profile=""):
    """The folder holding master.md: the career folder itself, or one of its profiles."""
    root = Path(folder).expanduser().resolve()
    found = profile_dirs(root)
    names = ", ".join(d.name for d in found) or "none"
    if profile:
        for d in found:
            if d.name == slugify(profile):
                return d
        fail(f"No profile '{profile}' in {root}. Profiles: {names}")
    if (root / "master.md").exists() or not found:
        return root
    if len(found) == 1:
        return found[0]
    fail(f"Several profiles exist ({names}). Choose one with --profile.")


def log_path(p, profile=""):
    p = Path(p).expanduser()
    return workspace(p, profile) / LOG_REL if p.is_dir() else p


def norm_company(s):
    s = s.lower()
    s = re.sub(r"\(.*?\)", " ", s)  # drop "(agency)", "(client: ...)"
    s = re.sub(COMPANY_SUFFIXES, " ", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def role_tokens(s):
    return {t for t in re.findall(r"[a-z0-9.+#]+", s.lower()) if t not in STOP_WORDS}


def similar_role(a, b):
    ta, tb = role_tokens(a), role_tokens(b)
    if not ta or not tb:
        return False
    return len(ta & tb) / len(ta | tb) >= 0.6


def cell(s):
    return (s or "").replace("|", "/").replace("\n", " ").strip()


def read_rows(path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Date |"):
            continue
        parts = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(parts) < len(COLUMNS):
            parts += [""] * (len(COLUMNS) - len(parts))
        rows.append(dict(zip(COLUMNS, parts[: len(COLUMNS)])))
    return rows


def ensure_log(path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Application Log\n\nOne row per job touched. Append as you go.\n\n" + HEADER, encoding="utf-8")


def find_dupes(rows, company, role, url=None):
    nc = norm_company(company)
    out = []
    for r in rows:
        if url and r["URL"] and r["URL"].rstrip("/") == url.rstrip("/"):
            out.append(r)
        elif nc and norm_company(r["Company"]) == nc and similar_role(r["Role"], role):
            out.append(r)
    return out


def all_dupes(path, company, role, url=None):
    """Matches in this log, then in the other profiles of the same person."""
    out = [(r, "") for r in find_dupes(read_rows(path), company, role, url)]
    ws = path.resolve().parent.parent
    person = slugify(profile_meta(ws).get("person", ""))
    if ws.parent.name == "profiles" and person:
        for d in profile_dirs(ws.parent.parent):
            if d != ws and slugify(profile_meta(d).get("person", "")) == person:
                out += [(r, f" | profile {d.name}") for r in find_dupes(read_rows(d / LOG_REL), company, role, url)]
    return out


def cmd_init(a):
    root = Path(a.folder).expanduser()
    if a.profile:
        slug = slugify(a.profile)
        if not slug:
            fail("--profile needs at least one letter a-z or digit.")
        root = root / "profiles" / slug
        root.mkdir(parents=True, exist_ok=True)
        meta = profile_meta(root)
        meta.update({k: v for k, v in [("person", a.person), ("profession", a.profession)] if v})
        (root / "profile.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    assets = Path(__file__).resolve().parent.parent / "assets"
    for d in ["inputs", "cvs", "applications"]:
        (root / d).mkdir(parents=True, exist_ok=True)
    for src, dst in [("master.template.md", "master.md"), ("answers.template.md", "answers.md"),
                     ("action-items.template.md", "applications/action-items.md")]:
        target = root / dst
        if not target.exists() and (assets / src).exists():
            shutil.copy(assets / src, target)
            if dst == "master.md" and a.profession:
                text = target.read_text(encoding="utf-8")
                target.write_text(text.replace("- Profession:", f"- Profession: {a.profession}", 1), encoding="utf-8")
    ensure_log(root / LOG_REL)
    print(f"Workspace ready at {root}. Put career material in {root / 'inputs'}.")


def cmd_profiles(a):
    root = Path(a.folder).expanduser()
    found = profile_dirs(root)
    if not found:
        print("Single profile workspace." if (root / "master.md").exists() else "No profiles yet. Run init.")
    for d in found:
        m = profile_meta(d)
        state = "setup incomplete" if missing_setup(d) else "ready"
        print(f"{d.name} | {m.get('person') or '?'} | {m.get('profession') or '?'} | {state}")
    return 0


def missing_setup(ws):
    problems = []
    for name, fields in REQUIRED.items():
        f = ws / name
        text = f.read_text(encoding="utf-8") if f.exists() else ""
        if not text:
            problems.append(f"{name} is missing")
            continue
        for field in fields:
            if not re.search(rf"^- {re.escape(field)}:[ \t]*\S", text, re.M):
                problems.append(f"{name}: '{field}' is empty")
    master = ws / "master.md"
    if master.exists() and not re.search(r"^Status: CONFIRMED by candidate on \d{4}-\d{2}-\d{2}\s*$",
                                         master.read_text(encoding="utf-8"), re.M):
        problems.append("master.md: not confirmed by the candidate")
    return problems


def cmd_ready(a):
    ws = workspace(a.folder, a.profile)
    problems = missing_setup(ws)
    if problems:
        print(f"NOT READY ({ws}). Finish setup before searching or applying:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"READY ({ws}).")
    return 0


def cmd_check(a):
    d = all_dupes(log_path(a.log, a.profile), a.company, a.role, a.url)
    if d:
        for r, where in d:
            print(f"DUPLICATE? {r['Date']} | {r['Company']} | {r['Role']} | {r['Status']}{where}")
        return 1
    print("OK, no earlier entry for this company and role.")
    return 0


def cmd_add(a):
    path = log_path(a.log, a.profile)
    ensure_log(path)
    d = all_dupes(path, a.company, a.role, a.url)
    if d and not a.force:
        for r, where in d:
            print(f"REFUSED, likely duplicate: {r['Date']} | {r['Company']} | {r['Role']} | {r['Status']}{where}")
        print("Use --force to log anyway (for example a status-only skip note).")
        return 1
    vals = [a.date or dt.date.today().isoformat(), a.company, a.role, a.location, a.source, a.cv, a.status, a.notes, a.url]
    with path.open("a", encoding="utf-8") as f:
        f.write("| " + " | ".join(cell(v) for v in vals) + " |\n")
    print(f"Logged: {a.company} | {a.role} | {a.status}")
    return 0


def cmd_status(a):
    path = log_path(a.log, a.profile)
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    nc = norm_company(a.company)
    for i in range(len(lines) - 1, -1, -1):
        line = lines[i]
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Date |"):
            continue
        parts = [c.strip() for c in line.strip().strip("|").split("|")]
        parts += [""] * (len(COLUMNS) - len(parts))
        row = dict(zip(COLUMNS, parts[: len(COLUMNS)]))
        if norm_company(row["Company"]) == nc and similar_role(row["Role"], a.role):
            row["Status"] = a.status
            if a.notes:
                row["Notes"] = (row["Notes"] + "; " if row["Notes"] else "") + a.notes
            lines[i] = "| " + " | ".join(cell(row[c]) for c in COLUMNS) + " |\n"
            path.write_text("".join(lines), encoding="utf-8")
            print(f"Updated: {row['Company']} | {row['Role']} -> {a.status}")
            return 0
    print("No matching row found.")
    return 1


def cmd_stats(a):
    rows = read_rows(log_path(a.log, a.profile))
    if a.since:
        rows = [r for r in rows if r["Date"] >= a.since]
    status = Counter(r["Status"].split(" ")[0].lower() if r["Status"] else "unknown" for r in rows)
    sent = [r for r in rows if r["Status"].lower().startswith(("applied", "rejected", "interview", "offer", "action", "unconfirmed"))]
    positive = [r for r in sent if any(p in r["Status"].lower() for p in POSITIVE)]
    rejected = [r for r in sent if r["Status"].lower().startswith("rejected")]
    print(f"Rows: {len(rows)}")
    print("By status: " + ", ".join(f"{k}={v}" for k, v in status.most_common()))
    print(f"Sent: {len(sent)} | Rejected: {len(rejected)} | Positive (interview/offer/action): {len(positive)}")
    if sent:
        print(f"Response rate (positive / sent): {100 * len(positive) / len(sent):.1f}%")
    for label, key in [("source", "Source"), ("CV", "CV")]:
        c = Counter(r[key] or "?" for r in sent)
        p = Counter(r[key] or "?" for r in positive)
        print(f"By {label}: " + ", ".join(f"{k}={v} (+{p.get(k, 0)})" for k, v in c.most_common(8)))
    skips = Counter(re.split(r"[.;,:(]", r["Notes"])[0].strip().lower()[:60] for r in rows if r["Status"].lower().startswith("skipped") and r["Notes"])
    if skips:
        print("Top skip reasons:")
        for k, v in skips.most_common(8):
            print(f"  {v} x {k}")
    waiting = [r for r in rows if r["Status"].lower().startswith(("needs", "queued"))]
    if waiting:
        print(f"Open handoffs / queued: {len(waiting)}")
        for r in waiting[:20]:
            print(f"  {r['Company']} | {r['Role']} | {r['Status']} | {r['Notes'][:80]}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init"); s.add_argument("folder"); s.set_defaults(fn=cmd_init)
    for opt in ["profile", "person", "profession"]:
        s.add_argument(f"--{opt}", default="")
    s = sub.add_parser("profiles"); s.add_argument("folder"); s.set_defaults(fn=cmd_profiles)
    s = sub.add_parser("ready"); s.add_argument("folder"); s.add_argument("--profile", default=""); s.set_defaults(fn=cmd_ready)
    for name, fn in [("check", cmd_check), ("add", cmd_add), ("status", cmd_status)]:
        s = sub.add_parser(name)
        s.add_argument("--log", default=".")
        s.add_argument("--profile", default="")
        s.add_argument("--company", required=True)
        s.add_argument("--role", required=True)
        s.add_argument("--url", default="")
        s.add_argument("--notes", default="")
        if name == "add":
            for opt in ["location", "source", "cv", "date"]:
                s.add_argument(f"--{opt}", default="")
            s.add_argument("--status", default="Applied")
            s.add_argument("--force", action="store_true")
        if name == "status":
            s.add_argument("--status", required=True)
        s.set_defaults(fn=fn)
    s = sub.add_parser("stats"); s.add_argument("--log", default="."); s.add_argument("--since", default=""); s.add_argument("--profile", default=""); s.set_defaults(fn=cmd_stats)
    a = p.parse_args()
    sys.exit(a.fn(a) or 0)


if __name__ == "__main__":
    main()
