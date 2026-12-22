"""Count real commits and code in the public repos. Standard library and git only.
Usage: stats.py  -> writes graphs/data.js
"""
import json, os, re, subprocess, tempfile, urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
USER, MINE = "AnanyaShukla0007", re.compile(r"ananya", re.I)
OUT = Path(__file__).with_name("data.js")
EXT = {"cs": "C#", "py": "Python", "ts": "TypeScript", "js": "JavaScript", "jsx": "JavaScript", "tsx": "TypeScript",
       "html": "HTML", "css": "CSS", "scss": "CSS", "java": "Java", "sql": "SQL", "ipynb": "Jupyter"}
SKIP = re.compile(r"(^|/)(node_modules|bin|obj|dist|build|venv|\.venv|site-packages|wwwroot/lib|Migrations|\.next|\.angular|vendor|packages|env|Lib)/|\.min\.|\.Designer\.cs$|package-lock", re.I)

def repos():
    try:
        q = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100")
        if os.getenv("GH_TOKEN"): q.add_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
        return [r["name"] for r in json.load(urllib.request.urlopen(q, timeout=30)) if not r["fork"]]
    except Exception:
        return os.getenv("REPOS", "").split()

def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, errors="replace", timeout=300).stdout

def main():
    months, hours, days, lang, per = Counter(), Counter(), Counter(), Counter(), {}
    seen = set()
    with tempfile.TemporaryDirectory() as t:
        for r in repos():
            if r == USER: continue  # the game commits here, so it would inflate the count
            d = f"{t}/{r}"
            git("clone", "-q", "--no-checkout", "--filter=blob:limit=400k", f"https://github.com/{USER}/{r}.git", d)
            if not Path(d).exists(): continue
            own = Counter()
            for line in git("log", "--all", "--no-merges", "--format=%H|%an %ae|%ad", "--date=format:%Y-%m|%H|%u", cwd=d).splitlines():
                h, who, ym, hr, wd = line.rsplit("|", 4)
                if h in seen or not MINE.search(who): continue
                seen.add(h); own[ym] += 1; months[ym] += 1; hours[int(hr)] += 1; days[int(wd)] += 1
            code = Counter()
            env = dict(os.environ, GIT_NO_LAZY_FETCH="1")
            tree = subprocess.run(["git", "ls-tree", "-r", "-l", "HEAD"], cwd=d, capture_output=True, text=True, env=env).stdout
            for line in tree.splitlines():
                meta, path = line.split("\t", 1); size = meta.split()[-1]; ext = path.rsplit(".", 1)[-1].lower()
                if ext in EXT and size.isdigit() and int(size) < 400_000 and not SKIP.search(path): code[EXT[ext]] += int(size)
            lang.update(code)
            per[r] = {"commits": sum(own.values()), "months": own, "lang": dict(code.most_common(4))}
    if not months: raise SystemExit("No commits found, keeping the old numbers")
    y, m = map(int, min(months).split("-")); ey, em = date.today().year, date.today().month
    run = []
    while (y, m) <= (ey, em):
        k = f"{y}-{m:02d}"; run.append([k, months[k]]); y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    data = {"updated": date.today().isoformat(), "months": run, "hours": [hours[i] for i in range(24)],
            "days": [days[i] for i in range(1, 8)], "lang": lang.most_common(), "repos": per}
    OUT.write_text("window.DATA=" + json.dumps(data) + "\n")
if __name__ == "__main__": main()
