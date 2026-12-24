"""Draw the README graphs from data.js and links.js. Standard library only."""
import json, math, re
from html import escape as X
from pathlib import Path
H = Path(__file__).resolve().parent
load = lambda f: json.loads(re.sub(r"^\s*window\.\w+=", "", (H / f).read_text()))
D, L = load("data.js"), load("links.js")
FONT = "ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace"
SERIF = "Georgia,'Times New Roman',serif"
# One paper-and-gingham look for both GitHub themes; every card carries its own background.
PRETTY = dict(bg="#FFFAF1", ln="#C2476A", lo=".3", txt="#6E1A38", mut="#7A5563", grid="#EBD5D3", s=["#C2476A", "#2A8ABF", "#C98A1C", "#8562BE"], rest="#B9A0A6", node="#FFFFFF")
TH = {"dark": PRETTY, "light": PRETTY}
DEFS, BOW, POSY = (H / "corner.txt").read_text().split("@@@")
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
hour = lambda h: f"{h % 12 or 12} {'AM' if h < 12 else 'PM'}"

def frame(t, w, h, label, title, sub=""):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{X(label)}" font-family="{FONT}">'
            f'<defs>{DEFS}<pattern id="gg" width="20" height="20" patternUnits="userSpaceOnUse"><rect width="20" height="20" fill="#FFF6F3"/><path d="M0 0h10v20h-10zM0 0h20v10h-20z" fill="#DF7F98" fill-opacity=".42"/></pattern></defs>'
            f'<rect width="{w}" height="{h}" rx="20" fill="url(#gg)"/><rect x="20" y="20" width="{w-40}" height="{h-40}" rx="8" fill="{t["bg"]}"/>'
            f'<g transform="translate({w-34} {h-30})">{POSY}</g><g transform="translate(36 26)">{BOW}</g>'
            f'<text x="80" y="56" font-size="27" font-family="{SERIF}" font-style="italic" font-weight="700" fill="{t["txt"]}">{X(title)}</text><text x="{w-40}" y="56" font-size="17" text-anchor="end" fill="{t["mut"]}">{X(sub)}</text>']
def bloom(x, y, r, c, core="#E9B23E"):
    petals = "".join(f'<ellipse cy="{-r*.62:.1f}" rx="{r*.36:.1f}" ry="{r*.5:.1f}" transform="rotate({a*60})"/>' for a in range(6))
    return f'<g transform="translate({x:.1f} {y:.1f})"><g fill="{c}">{petals}</g><circle r="{r*.34:.1f}" fill="{core}"/></g>'
def grow(attr, a, b, t, d=.8):  # final value is the base value, so it still reads with no animation
    e = t + d
    return f'<animate attributeName="{attr}" values="{a};{a};{b}" keyTimes="0;{t/e:.3f};1" calcMode="spline" keySplines="0 0 1 1;.2 .8 .3 1" dur="{e:.2f}s" fill="freeze"/>'

def commits(t):
    ms = D["months"]; tot = sum(n for _, n in ms); top = max(n for _, n in ms); best = max(ms, key=lambda m: m[1])[0]
    o = frame(t, 1180, 330, f"{tot} commits by month since {ms[0][0]}, busiest month {best} with {top}", f"{tot} commits, month by month")
    x0, y0, w, h = 40, 276, 1080, 156; st = w / len(ms); bw = min(st - 6, 34)
    for i, (k, n) in enumerate(ms):
        y, m = k.split("-"); x = x0 + i * st + (st - bw) / 2; bh = max(3, n / top * h) if n else 0
        mid = x + bw / 2
        if n: o.append(f'<g transform-origin="{mid:.1f} {y0}"><path d="M{mid:.1f} {y0}V{y0-bh:.1f}" stroke="#7E9560" stroke-width="4"/>' + (f'<path d="M{mid:.1f} {y0-bh*.35:.1f}q14 -4 18 -18q-15 2 -18 18M{mid:.1f} {y0-bh*.55:.1f}q-14 -4 -18 -18q15 2 18 18" fill="#A3B592"/>' if bh > 60 else "") + bloom(mid, y0 - bh, 17, t["s"][0] if n == top else "#E48DA5") + f'''<animateTransform attributeName="transform" type="scale" values="1 0;1 0;1 1" keyTimes="0;{(.2+i*.05)/(1+i*.05):.3f};1" calcMode="spline" keySplines="0 0 1 1;.2 .8 .3 1" dur="{1+i*.05:.2f}s" fill="freeze"/></g>''')
        if k == best or i == len(ms) - 1 and n: o.append(f'<text x="{x+bw/2:.1f}" y="{y0-bh-24:.1f}" font-size="17" text-anchor="middle" fill="{t["txt"]}">{n}</text>')
        if i % 3 == 0: o.append(f'<text x="{x+bw/2:.1f}" y="303" font-size="17" text-anchor="middle" fill="{t["mut"]}">{MON[int(m)-1]} {y[2:]}</text>')
    o.append(f'<path d="M{x0} {y0}H{x0+w}" stroke="{t["grid"]}" stroke-width="2"/>')
    return o + ["</svg>"]

def clock(t):
    hs = D["hours"]; top = max(hs); pk = hs.index(top)
    o = frame(t, 580, 420, f"Commits by hour of day. Peak at {hour(pk)}", "When I commit", f"Peak {hour(pk)}")
    cx, cy, r0, r1 = 290, 232, 42, 126
    for r in (r0, (r0 + r1) / 2, r1): o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["grid"]}" stroke-width="1.5"/>')
    for h, n in enumerate(hs):
        a0, a1 = [math.radians(h * 15 - 90 + d) for d in (-5.8, 5.8)]; r = r0 + (r1 - r0) * n / top
        if not n: continue
        p = lambda a, q: f"{cx+q*math.cos(a):.1f} {cy+q*math.sin(a):.1f}"
        o.append(f'<path fill="{t["s"][0] if h==pk else "#E9A3B6"}" d="M{p(a0,r0)}L{p(a0,r)}A{r:.1f} {r:.1f} 0 0 1 {p(a1,r)}L{p(a1,r0)}A{r0} {r0} 0 0 0 {p(a0,r0)}Z">{grow("opacity",0,1,.2+h*.06,.4)}</path>')
    for h, dx, dy, an in ((0, 0, -136, "middle"), (6, 138, 6, "start"), (12, 0, 148, "middle"), (18, -138, 6, "end")):
        o.append(f'<text x="{cx+dx}" y="{cy+dy}" font-size="17" text-anchor="{an}" fill="{t["mut"]}">{hour(h)}</text>')
    o.append(f'<path d="M{cx} {cy-r0+6}V{cy-r1}" stroke="{t["txt"]}" stroke-opacity=".55" stroke-width="2"><animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" dur="24s" repeatCount="indefinite"/></path></svg>')
    return o

def lang(t):
    top = D["lang"][:4]; tot = sum(n for _, n in D["lang"]); rows = top + [["Other", tot - sum(n for _, n in top)]]
    o = frame(t, 580, 420, "Code by language: " + ", ".join(f"{k} {n/tot:.0%}" for k, n in rows), "What it's written in")
    cx, cy, r, c = 165, 238, 92, 2 * math.pi * 92; at = 0
    for i, (k, n) in enumerate(rows):
        f = n / tot; col = (t["s"] + [t["rest"]])[i]; seg = max(f * c - 3, 1.5)
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="34" stroke-dasharray="{seg:.1f} {c-seg:.1f}" stroke-dashoffset="{-at*c:.1f}" transform="rotate(-90 {cx} {cy})">{grow("stroke-dasharray",f"0 {c:.1f}",f"{seg:.1f} {c-seg:.1f}",.2+i*.3,.7)}</circle>')
        y = 140 + i * 47; pct = f"{f:.0%}" if f >= .01 else "<1%"
        o.append(f'<rect x="316" y="{y-14}" width="16" height="16" rx="4" fill="{col}"/><text x="344" y="{y}" font-size="19" fill="{t["txt"]}">{X(k)}</text><text x="536" y="{y}" font-size="19" text-anchor="end" fill="{t["mut"]}">{X(pct)}</text>'); at += f
    o.append(f'<text x="{cx}" y="{cy+8}" font-size="30" font-family="{SERIF}" font-style="italic" font-weight="700" text-anchor="middle" fill="{t["txt"]}">{X(rows[0][0])}</text></svg>')
    return o

def timeline(t):
    o = frame(t, 1180, 350, "Timeline: Google Data Analytics June to August 2024. Club Literario president 2025 to 2026. Angaar Batch generative AI July to September 2025. Capgemini .NET December 2025 to May 2026 and August 2026. B.Tech AI and ML, finished June 2026", "Where I've been")
    px = lambda y, m: 40 + ((y - 2024) * 12 + m - 6) / 31 * 1100
    for y, m in ((2024, 7), (2025, 1), (2025, 7), (2026, 1), (2026, 7)):
        o.append(f'<path d="M{px(y,m):.0f} 72V300" stroke="{t["grid"]}" stroke-width="1.5"/><text x="{px(y,m):.0f}" y="322" font-size="17" text-anchor="middle" fill="{t["mut"]}">{MON[m-1]} {y}</text>')
    rows = [("B.Tech, AI and ML · GLA University", 0, [((2024, 6), (2026, 7))], 0), ("President · Club Literario", 3, [((2025, 1), (2026, 7))], 0),
            ("Google Data Analytics", 2, [((2024, 6), (2024, 9))], 1), ("Generative AI · Angaar Batch", 1, [((2025, 7), (2025, 10))], 1), (".NET full stack · Capgemini", 0, [((2025, 12), (2026, 6)), ((2026, 8), (2026, 9))], -1)]
    o.append(f'<defs>' + "".join(f'<linearGradient id="f{i}"><stop offset="0" stop-color="{t["s"][i]}" stop-opacity=".1"/><stop offset=".25" stop-color="{t["s"][i]}"/><stop offset="{.75 if i==3 else 1}" stop-color="{t["s"][i]}"/><stop offset="1" stop-color="{t["s"][i]}" stop-opacity="{.1 if i==3 else 1}"/></linearGradient>' for i in (0, 3)) + "</defs>")
    for i, (name, c, spans, side) in enumerate(rows):
        y = 80 + i * 44
        for a, b in spans:
            x, w = px(*a), px(*b) - px(*a)
            o.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="30" rx="8" fill="{f"url(#f{c})" if side==0 else t["s"][c]}">{grow("width",0,f"{w:.0f}",.2+i*.35)}</rect>')
        x, an = (px(*spans[-1][1]) + 12, "start") if side == 1 else (px(*spans[0][0]) - 12, "end")
        if side == 0: x, an = (px(*spans[0][0]) + px(*spans[0][1])) / 2, "middle"
        o.append(f'<text x="{x:.0f}" y="{y+21}" font-size="18" text-anchor="{an}" fill="{"#fff" if side==0 else t["txt"]}" font-weight="{700 if side==0 else 400}">{X(name)}</text>')
    return o + ["</svg>"]

def web(t):
    o = frame(t, 1180, 530, "Map of projects and jobs linked to the technology each one used", "What I built, and with what", "tap to drag & explore")
    pos = {n[0]: (n[2], n[3] + 50) for n in L["nodes"]}; kind = {n[0]: n[1] for n in L["nodes"]}
    for i, (a, b) in enumerate(L["edges"]):
        (x, y), (u, v) = pos[a], pos[b]; c = t["s"][0 if kind[a] == "build" else 2]
        o.append(f'<path d="M{x} {y}L{u} {v}" stroke="{c}" stroke-opacity=".45" stroke-width="2"/><circle r="3.5" fill="{c}"><animateMotion path="M{x} {y}L{u} {v}" dur="{2.6+i%4*.5}s" begin="-{i*.37:.2f}s" repeatCount="indefinite"/></circle>')
    for n, k, *_ in L["nodes"]:
        x, y = pos[n]
        if k == "tech": o.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{t["node"]}" stroke="{t["s"][1]}" stroke-width="2.5"/><text x="{min(x, 1140-len(n)*5.2):.0f}" y="{y+29}" font-size="17" text-anchor="middle" fill="{t["mut"]}" stroke="{t["bg"]}" stroke-width="5" paint-order="stroke">{X(n)}</text>')
        else:
            c = t["s"][0 if k == "build" else 2]
            o.append(f'<circle cx="{x}" cy="{y}" r="20" fill="{c}" fill-opacity=".25"><animate attributeName="r" values="18;25;18" dur="4s" repeatCount="indefinite"/></circle><circle cx="{x}" cy="{y}" r="15" fill="{c}"/><text x="{x}" y="{y-28}" font-size="19" font-weight="700" text-anchor="middle" fill="{t["txt"]}" stroke="{t["bg"]}" stroke-width="5" paint-order="stroke">{X(n)}</text>')
    o.append(f'<g font-size="17" fill="{t["mut"]}"><circle cx="48" cy="488" r="7" fill="{t["s"][0]}"/><text x="62" y="494">Project</text><circle cx="168" cy="488" r="7" fill="{t["s"][2]}"/><text x="182" y="494">Experience</text><circle cx="322" cy="488" r="6" fill="{t["node"]}" stroke="{t["s"][1]}" stroke-width="2.5"/><text x="336" y="494">Technology</text></g></svg>')
    return o

ICON = {"BharatClaim": '<path d="M6 0H46V58L36 50 26 58 16 50 6 58Z" fill="none" stroke="{c}" stroke-width="3"/><path d="M16 16H36M16 28H36" stroke="{c}" stroke-width="3"/><path d="M14 38l7 7 16-16" fill="none" stroke="{g}" stroke-width="4" stroke-dasharray="36"><animate attributeName="stroke-dashoffset" values="36;0;0;36" keyTimes="0;.25;.9;1" dur="4s" repeatCount="indefinite"/></path>',
 "TerraWatch": '<circle cx="28" cy="30" r="15" fill="none" stroke="{c}" stroke-width="3"/><path d="M13 30H43M28 15Q17 30 28 45Q39 30 28 15" fill="none" stroke="{c}" stroke-width="2"/><g><animateTransform attributeName="transform" type="rotate" values="0 28 30;360 28 30" dur="6s" repeatCount="indefinite"/><rect x="23" y="1" width="10" height="7" rx="2" fill="{g}"/></g>',
 "RAG Scraper": '<rect x="6" y="2" width="38" height="52" rx="5" fill="none" stroke="{c}" stroke-width="3"/><path d="M14 16H36M14 27H36M14 38H28" stroke="{c}" stroke-width="3"/><rect x="2" y="8" width="46" height="4" fill="{g}"><animate attributeName="y" values="6;46;6" dur="3.5s" repeatCount="indefinite"/></rect>',
 "ParkEase": '<path d="M2 4V54M28 4V54M54 4V54" stroke="{c}" stroke-width="3"/><rect x="33" y="14" width="16" height="30" rx="5" fill="{g}"><animate attributeName="y" values="70;14;14;70" keyTimes="0;.3;.85;1" dur="5s" repeatCount="indefinite"/></rect><rect x="7" y="14" width="16" height="30" rx="5" fill="{c}"/>'}
LINE = {"BharatClaim": "Finds what an insurer owes you", "TerraWatch": "Watches land change from space", "RAG Scraper": "Answers questions, no server", "ParkEase": "Finds and books your parking slot"}
def tile(t, n):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="580" height="120" viewBox="0 0 580 120" role="img" aria-label="{n}: {LINE[n]}. Open it" font-family="{FONT}"><rect x="1" y="1" width="578" height="118" rx="18" fill="{t["bg"]}" stroke="{t["ln"]}" stroke-opacity="{t["lo"]}"/><svg x="26" y="26" width="62" height="70" viewBox="-3 -6 62 70" >{ICON[n].format(c=t["s"][0], g=t["s"][1])}</svg>'
            f'<text x="112" y="54" font-size="23" font-weight="700" fill="{t["txt"]}">{n}</text><text x="112" y="84" font-size="18" fill="{t["mut"]}">{LINE[n]}</text><path d="M538 52l10 9-10 9" fill="none" stroke="{t["ln"]}" stroke-width="3"/></svg>']

def stl():
    """A 3D skyline of the monthly commits. GitHub lets visitors spin it."""
    o = ["solid commits"]; ms = D["months"]; top = max(n for _, n in ms); per = 6
    def box(x, y, z, a, b, c):
        v = [(x + a * (i & 1), y + b * (i >> 1 & 1), z + c * (i >> 2 & 1)) for i in range(8)]
        for q, n in (((0, 2, 3, 1), "0 0 -1"), ((4, 5, 7, 6), "0 0 1"), ((0, 1, 5, 4), "0 -1 0"), ((2, 6, 7, 3), "0 1 0"), ((0, 4, 6, 2), "-1 0 0"), ((1, 3, 7, 5), "1 0 0")):
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                o.append(f"facet normal {n}\nouter loop\n" + "\n".join("vertex " + " ".join(f"{c:g}" for c in v[k]) for k in tri) + "\nendloop\nendfacet")
    rows = math.ceil(len(ms) / per); box(-1, -1, -1, per * 5 + 1, rows * 5 + 1, 1)
    for i, (_, n) in enumerate(ms):
        if n: box(i % per * 5, (rows - 1 - i // per) * 5, 0, 4, 4, round(max(.4, n / top * 22), 2))
    return "\n".join(o + ["endsolid commits"])

def main():
    for name, t in TH.items():
        for f in (commits, clock, lang, timeline, web): (H / f"{f.__name__}-{name}.svg").write_text("\n".join(f(t)))
        for n in LINE: (H / f"{n.lower().replace(' ', '-')}-{name}.svg").write_text("\n".join(tile(t, n)))
    r = H.parent / "README.md"
    r.write_text(re.sub(r"(<!-- SKYLINE -->\n).*?(<!-- /SKYLINE -->)", lambda m: m[1] + "\n```stl\n" + stl() + "\n```\n\n" + m[2], r.read_text(), flags=re.S))
if __name__ == "__main__": main()
