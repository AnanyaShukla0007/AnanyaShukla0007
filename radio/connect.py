"""One-time Spotify sign-in. Run it on your own computer: python radio/connect.py
Nothing is saved to disk. Paste what it prints into GitHub > Settings > Secrets > Actions.
"""
import base64, json, secrets, urllib.parse, urllib.request, webbrowser
from getpass import getpass
from http.server import BaseHTTPRequestHandler, HTTPServer
BACK, STATE = "http://127.0.0.1:8888/callback", secrets.token_urlsafe(16)
cid, sec = input("Spotify Client ID: ").strip(), getpass("Spotify Client Secret (hidden as you type): ").strip()
code = {}
class Catch(BaseHTTPRequestHandler):
    def do_GET(self):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
        ok = q.get("state") == STATE and "code" in q
        if ok: code["v"] = q["code"]
        self.send_response(200 if ok else 400); self.end_headers()
        self.wfile.write(b"Done. Go back to the terminal." if ok else b"That sign-in did not match. Try again.")
    def log_message(self, *a): pass
url = "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode({"client_id": cid, "response_type": "code", "redirect_uri": BACK, "scope": "user-read-recently-played", "state": STATE})
print("Opening Spotify. If nothing opens, visit:\n" + url); webbrowser.open(url)
srv = HTTPServer(("127.0.0.1", 8888), Catch)
while "v" not in code: srv.handle_request()
key = base64.b64encode(f"{cid}:{sec}".encode()).decode()
r = urllib.request.Request("https://accounts.spotify.com/api/token", urllib.parse.urlencode({"grant_type": "authorization_code", "code": code["v"], "redirect_uri": BACK}).encode(), {"Authorization": "Basic " + key})
print("\nSPOTIFY_REFRESH_TOKEN:\n" + json.load(urllib.request.urlopen(r))["refresh_token"])
