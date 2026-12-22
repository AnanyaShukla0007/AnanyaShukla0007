"""Light the Stage: a word game visitors play from the profile README.

Usage: stage.py [guesses.jsonl replies.jsonl]   (no arguments = just redraw)
Each guess is an issue titled "stage: X". Standard library only.
"""
import json, re, sys
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
STATE, BOARD, README = ROOT / "play/state.json", ROOT / "play/board", ROOT / "README.md"
REPO = "AnanyaShukla0007/AnanyaShukla0007"
LIGHTS = 6
WORDS = [
    ("ENCORE", "What the crowd shouts when once was not enough"),
    ("EMBEDDING", "Meaning, squeezed into a list of numbers"),
    ("CHOREOGRAPHY", "Version control for footwork"),
    ("SATELLITE", "It photographs the Sundarbans without getting wet"),
    ("METAPHOR", "Says one thing is another, and gets away with it"),
    ("RETRIEVAL", "The R in RAG"),
    ("SPOTLIGHT", "Everyone wants it until it is on them"),
    ("CONTAINER", "Why it finally works on every machine"),
    ("SOLILOQUY", "Talking to yourself, but with an audience"),
    ("PIPELINE", "Data goes in one end, hopefully comes out the other"),
    ("APPLAUSE", "The human version of a 200 OK"),
    ("TRANSFORMER", "Attention is all it needs"),
    ("OPEN MIC", "Anyone can sign up, courage not included"),
    ("REGRESSION", "A line through the dots, or last week's bug returning"),
    ("BACKSTAGE", "Where the real production environment is"),
    ("NARRATOR", "Knows how it ends and will not say"),
    ("DEPENDENCY", "Someone else's code, now your problem"),
    ("REHEARSAL", "Staging, for performers"),
    ("DASHBOARD", "Where a million rows become one opinion"),
    ("CLIFFHANGER", "The chapter ends, your bedtime does not"),
]

def fresh(i, old=None):
    old = old or {}
    return {"word": i % len(WORDS), "hits": [], "misses": [], "turn": old.get("turn", 0),
            "seen": old.get("seen", 0), "last": old.get("last", ""), "wins": old.get("wins", 0),
            "score": old.get("score", {})}

def play(s, user, title):
    """Apply one guess and return the reply for the player."""
    m = re.fullmatch(r"\s*stage:\s*([A-Za-z])\s*", title)
    if not m:
        return "That needs to be one letter, like `stage: A`. Pick one on the profile and try again."
    c, word = m[1].upper(), WORDS[s["word"]][0]
    if c in s["hits"] + s["misses"]:
        return f"**{c}** has already been called this round. No light lost, so try another letter."
    s["turn"] += 1
    if c in word:
        s["hits"].append(c)
        pts = word.count(c)
        solved = all(x in s["hits"] for x in word if x != " ")
        pts += 3 if solved else 0
        s["score"][user] = s["score"].get(user, 0) + pts
        if solved:
            n = fresh(s["word"] + 1, s); n["wins"] += 1
            n["last"] = f"@{user} finished {word}. New word on stage."
            s.clear(); s.update(n)
            return f"**{word}!** You finished the word and earned {pts} points. A new word is on stage."
        s["last"] = f"@{user} found {c}"
        return f"**{c}** is in the word. That's {pts} point{'s' * (pts > 1)} for you."
    s["misses"].append(c)
    left = LIGHTS - len(s["misses"])
    if not left:
        n = fresh(s["word"] + 1, s); n["last"] = f"Blackout. The word was {word}. New word on stage."
        s.clear(); s.update(n)
        return f"No **{c}**, and that was the last light. The word was **{word}**. A new one is on stage."
    s["last"] = f"@{user} tried {c}. A light went out."
    return f"No **{c}** in this one. {left} light{'s' * (left > 1)} left."

def svg(s):
    word, clue = WORDS[s["word"]]
    on = LIGHTS - len(s["misses"])
    mono = "ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace"
    shown = " ".join(c if c in s["hits"] else "blank" for c in word if c != " ")
    o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="400" viewBox="0 0 1180 400" role="img" aria-label="Light the Stage. {on} of {LIGHTS} lights on. Word: {shown}. Clue: {escape(clue)}" font-family="{mono}">
<defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FDE68A" stop-opacity=".42"/><stop offset="1" stop-color="#FDE68A" stop-opacity="0"/></linearGradient>
<linearGradient id="c" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5B21B6"/><stop offset=".5" stop-color="#3B1580"/><stop offset="1" stop-color="#5B21B6"/></linearGradient>
<pattern id="f" width="36" height="400" patternUnits="userSpaceOnUse"><rect width="36" height="400" fill="url(#c)"/></pattern>
<clipPath id="r"><rect width="1180" height="400" rx="20"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="1180" height="400" fill="#07111F"/><path d="M0 330H1180V400H0Z" fill="#0F1D33"/><path d="M0 330H1180" stroke="#22D3EE" stroke-opacity=".3"/>''']
    for i in range(LIGHTS):
        x, lit = 215 + i * 150, i < on
        if lit:
            o.append(f'<path d="M{x-14} 50L{x-95} 352H{x+95}L{x+14} 50Z" fill="url(#b)"><animate attributeName="opacity" values="1;.72;1" dur="{4+i%3}s" repeatCount="indefinite"/></path>')
        o.append(f'<path d="M{x} 0V24" stroke="#64748B" stroke-width="3"/><path d="M{x-13} 24H{x+13}L{x+18} 50H{x-18}Z" fill="#334155"/><ellipse cx="{x}" cy="50" rx="17" ry="5" fill="{"#FDE68A" if lit else "#111827"}" stroke="#475569"/>')
    o.append('<path d="M0 0H96Q112 210 66 400H0Z" fill="url(#f)"/><path d="M1180 0H1084Q1068 210 1114 400H1180Z" fill="url(#f)"/>')
    w = min(64, 800 / len(word) - 8); step = w + 8; x = 590 - (len(word) * step - 8) / 2
    for c in word:
        if c != " ":
            hit = c in s["hits"]
            o.append(f'<rect x="{x:.1f}" y="140" width="{w:.1f}" height="78" rx="10" fill="{"#F8FAFC" if hit else "#0B1220"}" fill-opacity="{1 if hit else .82}" stroke="{"#F8FAFC" if hit else "#67E8F9"}" stroke-opacity=".7" stroke-width="1.5"/>')
            if hit:
                o.append(f'<text x="{x+w/2:.1f}" y="193" font-size="40" font-weight="700" text-anchor="middle" fill="#0F172A">{c}</text>')
        x += step
    o.append(f'<text x="590" y="268" font-size="21" text-anchor="middle" fill="#F8FAFC">{escape(clue)}</text>')
    status = f'{on} of {LIGHTS} lights on' + (f' · Not in the word: {" ".join(s["misses"])}' if s["misses"] else "")
    o.append(f'<text x="590" y="304" font-size="17" text-anchor="middle" fill="#CBD5E1">{status}</text>')
    o.append(f'<text x="590" y="372" font-size="17" text-anchor="middle" fill="#67E8F9">{escape(s["last"] or "The stage is yours. Call the first letter.")}</text></g></svg>')
    return "\n".join(o)

def block(s, name):
    used, keys = s["hits"] + s["misses"], []
    body = quote("Press the green button below to play this letter. The board updates in about a minute.")
    for c in map(chr, range(65, 91)):
        url = f"https://github.com/{REPO}/issues/new?title={quote('stage: ' + c)}&amp;body={body}"
        keys.append(f"<kbd>&nbsp;<s>{c}</s>&nbsp;</kbd>" if c in used else f'<a href="{url}"><kbd>&nbsp;<b>{c}</b>&nbsp;</kbd></a>')
    top = sorted(s["score"].items(), key=lambda kv: -kv[1])[:5]
    out = ['<div align="center">', "", f'<img src="./play/board/{name}" width="100%" alt="Light the Stage: the current word, its clue and the lights left">', "",
           " ".join(keys[:13]) + "<br>", " ".join(keys[13:]), ""]
    if top:
        out += ["**Front row:** " + " · ".join(f"[{u}](https://github.com/{u}) {n}" for u, n in top) + f" &nbsp;|&nbsp; Words finished: {s['wins']}", ""]
    return "\n".join(out + ["</div>"])

def main():
    s = json.loads(STATE.read_text()) if STATE.exists() else fresh(0)
    if len(sys.argv) == 3:
        replies = []
        for line in Path(sys.argv[1]).read_text().splitlines():
            g = json.loads(line)
            if not g["title"].startswith("stage:"):
                continue
            if g["number"] <= s["seen"]:  # already played, only the reply was lost
                reply = "This guess has already been played."
            else:
                reply = play(s, g["user"], g["title"]); s["seen"] = g["number"]
            replies.append({"number": g["number"], "reply": f"{reply}\n\n[Back to the stage](https://github.com/{REPO.split('/')[0]})"})
        Path(sys.argv[2]).write_text("".join(json.dumps(r) + "\n" for r in replies))
    BOARD.mkdir(exist_ok=True)
    name = f"turn-{s['turn']}.svg"  # a new name each turn gets past GitHub's image cache
    for f in BOARD.glob("turn-*.svg"):
        f.unlink()
    (BOARD / name).write_text(svg(s))
    STATE.write_text(json.dumps(s, indent=1) + "\n")
    md = README.read_text()
    README.write_text(re.sub(r"(<!-- STAGE -->\n).*?(<!-- /STAGE -->)", lambda m: m[1] + block(s, name) + "\n" + m[2], md, flags=re.S))

if __name__ == "__main__":
    main()
