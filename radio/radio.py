"""Fetch the last songs played and redraw the radio. Standard library only.

ListenBrainz: put the username in radio/user.js (free, no keys)
Or Spotify Premium: SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REFRESH_TOKEN
or Last.fm: LASTFM_USER, LASTFM_KEY. With none set it only redraws.
"""
import base64, json, os, re, urllib.parse, urllib.request
from html import escape as X
from pathlib import Path
H = Path(__file__).resolve().parent
E = lambda k: os.getenv(k, "").strip()
MONO = "ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace"

def get(url, data=None, **head):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data, head), timeout=30))

def spotify():
    key = base64.b64encode(f"{E('SPOTIFY_CLIENT_ID')}:{E('SPOTIFY_CLIENT_SECRET')}".encode()).decode()
    tok = get("https://accounts.spotify.com/api/token", urllib.parse.urlencode({"grant_type": "refresh_token", "refresh_token": E("SPOTIFY_REFRESH_TOKEN")}).encode(), Authorization="Basic " + key)["access_token"]
    for i in get("https://api.spotify.com/v1/me/player/recently-played?limit=20", Authorization="Bearer " + tok)["items"]:
        t = i["track"]
        yield {"name": t["name"], "artist": ", ".join(a["name"] for a in t["artists"]), "uri": t["uri"], "url": t["external_urls"].get("spotify", "")}

def lastfm():
    q = urllib.parse.urlencode({"method": "user.getrecenttracks", "user": E("LASTFM_USER"), "api_key": E("LASTFM_KEY"), "format": "json", "limit": 20})
    for t in get("https://ws.audioscrobbler.com/2.0/?" + q)["recenttracks"]["track"]:
        n, a = t["name"], t["artist"]["#text"]
        yield {"name": n, "artist": a, "uri": "", "url": "https://open.spotify.com/search/" + urllib.parse.quote(f"{n} {a}")}

def lb_user():
    m = re.search(r"'([\w .-]*)'", (H / "user.js").read_text()) if (H / "user.js").exists() else None
    return m[1] if m else ""

def listenbrainz():
    for l in get(f"https://api.listenbrainz.org/1/user/{urllib.parse.quote(lb_user())}/listens?count=40", **{"User-Agent": "ananya-profile-radio/1.0"})["payload"]["listens"]:
        m = l["track_metadata"]; n, a = m["track_name"], m["artist_name"]
        k = re.search(r"open\.spotify\.com/track/(\w{22})", (m.get("additional_info") or {}).get("spotify_id") or "")
        yield {"name": n, "artist": a, "uri": "spotify:track:" + k[1] if k else "", "url": "https://" + k[0] if k else "https://open.spotify.com/search/" + urllib.parse.quote(f"{n} {a}")}

def cut(s, n): return s if len(s) <= n else s[:n - 1].rstrip() + "…"

def draw(tracks):
    t = tracks[0] if tracks else None
    top, sub, tag = (cut(t["name"], 30), cut(t["artist"], 40), "RECENTLY PLAYED ARTIST" if t.get("kind") == "artist" else "LAST PLAYED ON SPOTIFY") if t else ("Ananya's Spotify", "Press play to tune in", "88.1 SPOTIFY")
    o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="330" viewBox="0 0 1180 330" role="img" aria-label="A radio. {X(tag.capitalize())}: {X(top)}, {X(sub)}. Select to play" font-family="{MONO}">
<defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4C1D95"/><stop offset="1" stop-color="#2E1065"/></linearGradient><pattern id="g" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="7" cy="7" r="3.2" fill="#12082B"/></pattern></defs>
<path d="M210 40Q220 8 260 8H920Q960 8 970 40" fill="none" stroke="#64748B" stroke-width="9"/>
<rect x="4" y="34" width="1172" height="292" rx="34" fill="url(#b)"/><rect x="14" y="44" width="1152" height="272" rx="26" fill="none" stroke="#C4B5FD" stroke-opacity=".3" stroke-width="2"/>''']
    for cx in (160, 1020):
        o.append(f'<circle cx="{cx}" cy="180" r="112" fill="#1E0B4B" stroke="#C4B5FD" stroke-opacity=".45" stroke-width="4"/><circle cx="{cx}" cy="180" r="98" fill="url(#g)"/><circle cx="{cx}" cy="180" r="36" fill="#2E1065" stroke="#C4B5FD" stroke-opacity=".5" stroke-width="3"><animate attributeName="r" values="36;40;36;38;36" dur="1.2s" repeatCount="indefinite"/></circle>')
    o.append(f'<rect x="300" y="68" width="580" height="142" rx="14" fill="#07111F" stroke="#C4B5FD" stroke-opacity=".35" stroke-width="2"/><text x="324" y="100" font-size="17" letter-spacing="1" fill="#1ED760">{tag}</text><text x="324" y="140" font-size="27" font-weight="700" fill="#F8FAFC">{X(top)}</text><text x="324" y="170" font-size="19" fill="#A3B3C9">{X(sub)}</text>')
    for i in range(28):
        v = [6 + (i * 7 + k * k * 5 + k * i * 3) % 17 for k in range(5)]; v.append(v[0]); x = 324 + i * 19.2
        o.append(f'<rect x="{x:.1f}" y="{202-v[0]}" width="13" height="{v[0]}" rx="2" fill="#1ED760"><animate attributeName="height" values="{";".join(map(str, v))}" dur="{1.1+i%5*.17:.2f}s" repeatCount="indefinite"/><animate attributeName="y" values="{";".join(str(202-q) for q in v)}" dur="{1.1+i%5*.17:.2f}s" repeatCount="indefinite"/></rect>')
    o.append('<path d="M324 262H700" stroke="#C4B5FD" stroke-opacity=".5" stroke-width="3"/>' + "".join(f'<path d="M{324+i*18.8:.1f} 262v{-14 if i%5==0 else -8}" stroke="#C4B5FD" stroke-opacity=".6" stroke-width="2"/>' for i in range(21))
      + '<text x="324" y="292" font-size="17" fill="#C4B5FD">88</text><text x="700" y="292" font-size="17" text-anchor="end" fill="#C4B5FD">108 FM</text><path d="M330 240V270" stroke="#FBBF24" stroke-width="5" stroke-linecap="round"><animateTransform attributeName="transform" type="translate" values="0 0;5 0;-3 0;0 0" dur="5s" repeatCount="indefinite"/></path>'
      + '<rect x="726" y="228" width="154" height="66" rx="33" fill="#1ED760"/><path d="M756 247V275L779 261Z" fill="#07111F"/><text x="792" y="269" font-size="22" font-weight="700" fill="#07111F">Play</text></svg>')
    (H / "radio.svg").write_text("\n".join(o))

STATIONS = [("spotify", "88.1", "Spotify"), ("linkedin", "91.5", "LinkedIn"), ("github", "94.7", "GitHub"), ("portfolio", "98.3", "Portfolio"), ("graphs", "102.6", "Graphs"), ("email", "106.4", "Email")]
def buttons():
    for i, (f, mhz, name) in enumerate(STATIONS):
        (H / f"{f}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="190" height="84" viewBox="0 0 190 84" role="img" aria-label="{name}" font-family="{MONO}"><rect x="4" y="8" width="182" height="74" rx="14" fill="#1E0B4B"/><rect x="4" y="2" width="182" height="74" rx="14" fill="#4C1D95" stroke="#C4B5FD" stroke-opacity=".5" stroke-width="2"/><circle cx="24" cy="24" r="5" fill="#FBBF24"><animate attributeName="opacity" values="1;.25;.25;1" keyTimes="0;.17;.83;1" dur="6s" begin="-{6-i}s" repeatCount="indefinite"/></circle><text x="95" y="31" font-size="17" text-anchor="middle" fill="#C4B5FD">{mhz}</text><text x="95" y="60" font-size="22" font-weight="700" text-anchor="middle" fill="#F8FAFC">{name}</text></svg>')

def main():
    f = H / "now.js"; old = json.loads(re.sub(r"^window\.\w+=", "", f.read_text())) if f.exists() else []
    src = listenbrainz if lb_user() else spotify if E("SPOTIFY_REFRESH_TOKEN") else lastfm if E("LASTFM_KEY") else None
    tracks = []
    for t in (src() if src else []):
        if all((t["name"], t["artist"]) != (q["name"], q["artist"]) for q in tracks): tracks.append(t)
    tracks = tracks[:8] or old
    f.write_text("window.NOW=" + json.dumps(tracks) + "\n"); draw(tracks); buttons()
    print(f"{len(tracks)} songs" if src else "Nothing connected yet, so the last saved songs stay")
if __name__ == "__main__": main()
