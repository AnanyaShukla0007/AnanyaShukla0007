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
    """Write the song onto the record player. The artwork lives in template.svg."""
    t = tracks[0] if tracks else None
    top, sub, tag = (cut(t["name"], 30), cut(t["artist"], 34), "recently played artist" if t.get("kind") == "artist" else "last played on Spotify") if t else ("Ananya's Spotify", "Press play to tune in", "now spinning")
    size = 52 if len(top) <= 17 else 42 if len(top) <= 22 else 32
    s = (H / "template.svg").read_text()
    for k, v in (("LABEL", f"{tag.capitalize()}: {top}, {sub}"), ("TAG", tag), ("SIZE", size), ("TOP", top), ("SUB", sub)): s = s.replace(f"@@{k}@@", X(str(v)))
    (H / "radio.svg").write_text(s)

def main():
    f = H / "now.js"; old = json.loads(re.sub(r"^window\.\w+=", "", f.read_text())) if f.exists() else []
    src = listenbrainz if lb_user() else spotify if E("SPOTIFY_REFRESH_TOKEN") else lastfm if E("LASTFM_KEY") else None
    tracks = []
    for t in (src() if src else []):
        if all((t["name"], t["artist"]) != (q["name"], q["artist"]) for q in tracks): tracks.append(t)
    tracks = tracks[:8] or old
    f.write_text("window.NOW=" + json.dumps(tracks) + "\n"); draw(tracks)
    print(f"{len(tracks)} songs" if src else "Nothing connected yet, so the last saved songs stay")
if __name__ == "__main__": main()
