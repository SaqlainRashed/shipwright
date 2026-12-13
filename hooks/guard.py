#!/usr/bin/env python3
"""Shipwright guard: a Claude Code PreToolUse hook for Bash.

deny -> AI attribution in commits / PRs (Co-Authored-By: Claude, "Generated with Claude Code"),
        including messages passed by file (-F, --body-file).
ask  -> irreversible or shared-state commands: force-push, remote branch deletes, push to main
        when the repo has a preprod/staging branch, PR merges, reset --hard, clean -f, rm -r
        outside throwaway paths, destructive SQL, database resets, cloud deletes, deploys,
        terraform destroy, skipping git hooks.
Everything else passes silently. Stdlib only. Self-test: python3 guard.py --test
"""
import json, os, re, shlex, subprocess, sys

ATTRIBUTION = re.compile(r"co-authored-by:\s*claude|generated with \[?claude code|🤖 generated", re.I)
GIT = r"\bgit(?:\s+-[Cc]\s+\S+)*\s+"
WRITES_TEXT = re.compile(GIT + r"(commit|tag|notes)\b|\bgh\s+(pr|issue|release)\s+(create|edit|comment)\b")
MSG_FILE = re.compile(r"(?:\s-F|\s--file|\s--body-file)[\s=]+(\"[^\"]+\"|'[^']+'|\S+)")
# message bodies are text, not commands: strip them before the ask rules
MSG_TEXT = re.compile(r"\s(-m|--message|--body|--title|-t|-b)[\s=]+(\"(?:[^\"\\]|\\.)*\"|'[^']*'|\$\(cat\s+<<.*?\n\s*\w+\s*\))", re.S)

ASK_RULES = [
    (GIT + r"push\b[^;&|]*(\s--force\b|\s-\w*f\w*\b|\s--force-with-lease\b|\s\+\S)", "force-push"),
    (GIT + r"push\b[^;&|]*(\s--delete\b|\s-d\b|\s:\S)", "deleting a remote branch"),
    (r"\bgh\s+pr\s+merge\b", "merging a PR"),
    (r"\bgh\s+repo\s+(delete|archive)\b", "deleting a GitHub repo"),
    (GIT + r"reset\s+[^;&|]*--hard\b", "git reset --hard discards work"),
    (GIT + r"clean\s+[^;&|]*(-\w*f|--force)", "git clean deletes untracked files"),
    (GIT + r"branch\s+[^;&|]*(-D\b|--delete\s+--force)", "force-deleting a branch"),
    (GIT + r"(checkout|restore)\s+(--\s+)?\.(\s|$)", "discarding all local changes"),
    (GIT + r"checkout\s+[^;&|]*(-f\b|--force\b)", "checkout --force discards changes"),
    (GIT + r"stash\s+(clear|drop)\b", "dropping stashed work"),
    (r"--no-verify\b|" + GIT + r"commit\b[^;&|]*\s-\w*n\b", "skipping git hooks"),
    (r"\bfind\b[^;&|]*\s-delete\b", "find -delete"),
    (r"\b(dropdb|prisma\s+migrate\s+reset|supabase\s+db\s+reset)\b", "dropping / resetting a database"),
    (r"\bterraform\s+(destroy|apply\s+[^;&|]*-auto-approve)", "terraform destroy/auto-approve"),
    (r"\bkubectl\s+delete\b", "deleting Kubernetes resources"),
    (r"\bgcloud\b[^;&|]*\s(delete|remove)\b", "deleting a GCP resource"),
    (r"\bgcloud\s+(run\s+deploy|app\s+deploy|functions\s+deploy)\b|\bvercel\b[^;&|]*--prod\b|\bfirebase\s+deploy\b", "deploying"),
    (r"\baws\b[^;&|]*\s(delete-\S+|terminate-instances|rb|rm)\b", "deleting an AWS resource"),
    (r"\bbq\s+rm\b|\bgsutil\b[^;&|]*\srm\b|\bgcloud\s+storage\s+rm\b", "deleting cloud data"),
    (r"\bvercel\s+(rm|remove)\b", "deleting a deployment"),
    (r"\bdocker\s+(system\s+prune|volume\s+(rm|prune))\b", "deleting Docker data/volumes"),
]
SQL_TOOL = r"\b(psql|mysql|sqlite3|duckdb|clickhouse|bq\s+query|supabase\s+db|prisma\s+db\s+execute)\b"
SQL_RULE = r"\b(drop\s+(table|database|schema)|truncate\s+table|delete\s+from)\b"
THROWAWAY = {"node_modules", ".next", "dist", "build", "out", ".turbo", ".cache", "cache", "__pycache__",
             ".pytest_cache", "coverage", ".venv", "venv", ".parcel-cache", ".svelte-kit", ".nuxt"}


def safe_rm_target(t):
    t = t.strip("'\"")
    if ".." in t.split("/") or t in ("", "/", "~", "*", ".", "./"):
        return False
    path = os.path.normpath(os.path.expanduser(t.rstrip("*").rstrip("/") or t))
    if re.match(r"^(/private)?/tmp/claude-", path):  # agents' session data: never without asking
        return False
    if re.match(r"^(/private)?/tmp/[^/]+", path):
        return True
    return any(x in THROWAWAY or x.startswith(".next") for x in path.split("/") if x)


def rm_risk(cmd):
    for seg in re.split(r"[;&|]+", cmd):
        try:
            toks = shlex.split(seg)
        except ValueError:
            toks = seg.split()
        for i, t in enumerate(toks):
            if (t != "rm" and not t.endswith("/rm")) or (i and toks[i - 1] == "git"):
                continue
            args = toks[i + 1:]
            flags = [a for a in args if a.startswith("-")]
            recursive = any(a == "--recursive" or (not a.startswith("--") and re.search(r"[rR]", a)) for a in flags)
            targets = [a for a in args if not a.startswith("-")]
            if recursive and (not targets or not all(safe_rm_target(a) for a in targets)):
                return "rm -r outside throwaway paths"
    return None


def _git(cwd, *args):
    try:
        return subprocess.run(["git", "-C", cwd or ".", *args], capture_output=True, text=True, timeout=3).stdout
    except Exception:
        return ""


def pushes_to_protected_main(cmd, cwd):
    m = re.search(GIT + r"push\b([^;&|]*)", cmd)
    if not m:
        return False
    cds = re.findall(r"\bcd\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)", cmd[:m.start()])  # `cd repo && git push`
    if cds:
        cwd = os.path.join(cwd or ".", os.path.expanduser(cds[-1].strip("'\"")))
    cur = _git(cwd, "rev-parse", "--abbrev-ref", "HEAD").strip()
    refs = [t for t in m.group(m.lastindex).split() if not t.startswith("-")][1:]  # drop the remote name
    refs = [cur if r == "HEAD" else r for r in refs]
    hits = any(re.fullmatch(r"(\S*:)?(refs/heads/)?(main|master)", r) for r in refs) if refs else cur in ("main", "master")
    if not hits:
        return False
    return bool(re.search(r"(^|/)(preprod|staging)$", _git(cwd, "branch", "-a", "--format=%(refname:short)"), re.M))


def attribution_in_files(cmd, cwd):
    for m in MSG_FILE.finditer(cmd):
        path = os.path.join(cwd or ".", os.path.expanduser(m.group(1).strip("'\"")))
        try:
            with open(path, encoding="utf-8", errors="ignore") as f:
                if ATTRIBUTION.search(f.read(200_000)):
                    return True
        except OSError:
            pass
    return False


def decide(cmd, cwd=None):
    if WRITES_TEXT.search(cmd) and (ATTRIBUTION.search(cmd) or attribution_in_files(cmd, cwd)):
        return "deny", "Shipwright: no AI attribution in commits, PRs or comments. Remove the Co-Authored-By / 'Generated with Claude Code' line and retry."
    code = MSG_TEXT.sub(" ", cmd)
    why = next((w for p, w in ASK_RULES if re.search(p, code)), None)
    if not why and re.search(SQL_TOOL, code) and re.search(SQL_RULE, code, re.I):
        why = "destructive SQL"
    why = why or rm_risk(code)
    if why:
        return "ask", f"Shipwright guard: {why}. Confirm this is intended."
    if pushes_to_protected_main(code, cwd):
        return "ask", "Shipwright guard: this repo uses a preprod/staging flow; pushing to main skips it."
    return None, None


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    if data.get("tool_name") != "Bash":
        return
    decision, reason = decide(data.get("tool_input", {}).get("command", ""), data.get("cwd"))
    if decision:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": decision,
                                                 "permissionDecisionReason": reason}}))


def test():
    import tempfile
    tmp = tempfile.mkdtemp()
    with open(os.path.join(tmp, "msg.txt"), "w") as f:
        f.write("fix\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n")
    cases = {
        # attribution
        'git commit -m "fix\n\nCo-Authored-By: Claude Opus <noreply@anthropic.com>"': "deny",
        'gh pr create --body "x 🤖 Generated with [Claude Code](https://claude.com)"': "deny",
        "git commit -F msg.txt": "deny",
        'git commit -m "add login"': None,
        'git commit -m "docs: explain git reset --hard and rm -rf src"': None,
        'echo "Co-Authored-By: Claude" > notes.txt': None,
        # git
        "git push --force origin feat": "ask",
        "git push -f": "ask",
        "git push -fu origin feat": "ask",
        "git push -u origin feat": None,
        "git push origin feat/login": None,
        "git push origin feature/main": None,
        "git push --delete origin preprod": "ask",
        "gh pr merge 12 --squash": "ask",
        "gh repo delete x/y": "ask",
        "git reset --hard HEAD~1": "ask",
        "git -C repo reset --hard": "ask",
        "git clean -fd": "ask",
        "git clean --force -d": "ask",
        "git checkout .": "ask",
        "git checkout -f": "ask",
        "git checkout main": None,
        "git branch -d feat": None,
        "git branch -D feat": "ask",
        "git stash clear": "ask",
        "git commit -n -m wip": "ask",
        "git rm -r --cached node_modules": None,
        # rm
        "rm -rf node_modules .next": None,
        "rm -rf .next/cache dist/* .venv": None,
        "rm -rf /tmp/build-xyz": None,
        "rm -rf /private/tmp/claude-501": "ask",
        "rm -rf /private/tmp/claude-501/x": "ask",
        "rm -rf src": "ask",
        "rm src -rf": "ask",
        "rm --recursive ./src": "ask",
        "rm --recursive --force ~/Developer": "ask",
        "rm -r -f ~": "ask",
        "rm -rf /tmp/../Users/me/Documents": "ask",
        "rm -rf ../../other/dist": "ask",
        "rm -rf tmp_backup_of_client_data": "ask",
        "rm file.txt": None,
        "find . -name '*.log' -delete": "ask",
        # data / cloud
        "psql -c 'DROP TABLE users'": "ask",
        "psql $DB -c 'delete from users'": "ask",
        "grep -ri 'drop table' .": None,
        "dropdb prod": "ask",
        "npx prisma migrate reset --force": "ask",
        "kubectl delete ns prod": "ask",
        "bq rm -t ds.t": "ask",
        "docker system prune --volumes": "ask",
        "gcloud run services delete api --region x": "ask",
        "gcloud run services list": None,
        "gcloud run deploy api --source .": "ask",
        "vercel --prod": "ask",
        "vercel": None,
        "terraform destroy": "ask",
        "npm test && npm run build": None,
    }
    bad = [(c, e, decide(c, tmp)[0]) for c, e in cases.items() if decide(c, tmp)[0] != e]
    # main-branch protection needs a real repo with a preprod branch
    repo = os.path.join(tmp, "repo")
    for a in (["init", "-q", "-b", "main", repo], ["-C", repo, "commit", "-q", "--allow-empty", "-m", "x"], ["-C", repo, "branch", "preprod"]):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True)
    for c, e, cwd in [("git push", "ask", repo), ("git push origin HEAD", "ask", repo), ("git push origin main", "ask", repo),
                      ("git merge preprod && git push", "ask", repo), (f"cd {repo} && git push origin main", "ask", "/"),
                      ("git push origin feat", None, repo)]:
        if decide(c, cwd)[0] != e:
            bad.append((c, e, decide(c, cwd)[0]))
    total = len(cases) + 6
    for c, e, got in bad:
        print(f"FAIL expected={e} got={got}: {c!r}")
    print(f"{total - len(bad)}/{total} passed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    test() if "--test" in sys.argv else main()
