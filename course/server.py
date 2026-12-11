"""Progressive Learning course server: a stripped-down course page for the videos
in this repo. Standard library only (any Python 3.9+), no build step.

  python course/server.py [--port 8377] [--host 127.0.0.1]

Discovers everything on every request, so new videos show up without a restart:
  * topics  = top-level folders of the repo that contain *.mp4 (cpp/, linux/, ...)
  * videos  = <topic>/<id>.mp4, titled from src/<topic>/<id>/TITLE, with
              src/<topic>/<id>/transcript.md as the transcript and
              src/<topic>/<id>/slides.md as the copyable code slides
  * plan    = plan/PLAN-*.md (weeks, days, video ids, titles, descriptions)
Progress (watched flag + resume position) is kept in course/progress.json.
"""
import argparse
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WEB = HERE / "web"
PROGRESS = HERE / "progress.json"
POSTERS = ROOT / "temp" / "course" / "posters"
SKIP_DIRS = {"src", "temp", "plan", "course", ".git", ".claude", "node_modules"}
ID_RE = re.compile(r"^[A-Za-z0-9_\-]+$")
TOPIC_NAMES = {
    "cpp": "C++", "linux": "Linux systems programming", "arch": "Architecture & OS",
    "rust": "Rust", "crypto": "Crypto & security", "dsa": "Data structures & algorithms", "tools": "Tooling & debugging",
    "net": "Networking",
}
_lock = threading.Lock()


# ---------------------------------------------------------------- discovery
def topic_of(vid):
    m = re.match(r"^([a-z]+)\d", vid)
    return m.group(1) if m else None


def read_title(topic, vid):
    t = ROOT / "src" / topic / vid / "TITLE"
    if t.exists():
        return t.read_text(encoding="utf-8").strip()
    return vid.replace("_", " ")


def discover_videos():
    """{id: {...}} for every rendered mp4 in a top-level topic folder."""
    out = {}
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir()):
        if d.name in SKIP_DIRS or d.name.startswith("."):
            continue
        for f in sorted(d.glob("*.mp4")):
            vid = f.stem
            if not ID_RE.match(vid):
                continue
            out[vid] = {
                "id": vid, "topic": d.name, "title": read_title(d.name, vid),
                # relative URLs: the page is served at / here and at /learn/ on the website
                "src": f"media/{d.name}/{f.name}", "poster": f"poster/{d.name}/{vid}.jpg",
                "size": f.stat().st_size, "mtime": int(f.stat().st_mtime),
                "transcript": (ROOT / "src" / d.name / vid / "transcript.md").exists(),
                "slides": (ROOT / "src" / d.name / vid / "slides.md").exists(),
            }
    return out


DAY_RE = re.compile(r"^\*\*(Mon|Tue|Wed|Thu|Fri|Sat|Sun)\b[^*]*\*\*")
WEEK_RE = re.compile(r"^##\s+Week\s+(\d+)\s*(?:\(([^)]*)\))?\s*:?\s*(.*)$")
ITEM_RE = re.compile(r"^-\s+\[( |x|X)\]\s+`([^`]+)`:\s*\*\*(.+?)\*\*\s*(.*)$")


def parse_plans():
    """Ordered list of plan days: {plan, week, week_title, dates, day, items:[...]}."""
    days = []
    for pf in sorted((ROOT / "plan").glob("PLAN-*.md")):
        week = wtitle = wdates = None
        cur = None
        for line in pf.read_text(encoding="utf-8").splitlines():
            m = WEEK_RE.match(line)
            if m:
                week, wdates, wtitle = int(m.group(1)), m.group(2) or "", m.group(3).strip()
                continue
            m = DAY_RE.match(line)
            if m and week is not None:
                dm = re.search(r"\((\d{4}-\d{2}-\d{2})\)", line)
                cur = {"plan": pf.stem, "week": week, "week_title": wtitle, "dates": wdates,
                       "day": m.group(1), "date": dm.group(1) if dm else None, "items": []}
                days.append(cur)
                continue
            m = ITEM_RE.match(line)
            if m and cur is not None:
                title = m.group(3).strip().rstrip(".")
                cur["items"].append({"id": m.group(2), "topic": topic_of(m.group(2)),
                                     "title": title, "desc": m.group(4).strip(),
                                     "rendered_in_plan": m.group(1).lower() == "x"})
    return days


# ---------------------------------------------------------------- progress
def load_progress():
    try:
        return json.loads(PROGRESS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_progress(data):
    tmp = PROGRESS.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, sort_keys=True), encoding="utf-8")
    os.replace(tmp, PROGRESS)


def library():
    vids = discover_videos()
    days = parse_plans()
    prog = load_progress()
    planned = {}
    for i, d in enumerate(days):
        for it in d["items"]:
            planned[it["id"]] = {**it, "day_index": i}
    topics = {}
    for vid, v in vids.items():
        topics.setdefault(v["topic"], set()).add(vid)
    for vid, it in planned.items():
        if it["topic"]:
            topics.setdefault(it["topic"], set()).add(vid)
    order = list(TOPIC_NAMES)
    topic_list = []
    for t in sorted(topics, key=lambda x: (order.index(x) if x in order else 99, x)):
        ids = sorted(topics[t], key=lambda x: (planned.get(x, {}).get("day_index", 10**6), x))
        topic_list.append({"id": t, "name": TOPIC_NAMES.get(t, t), "videos": ids,
                           "folder_exists": (ROOT / t).is_dir()})
    # today = first plan day that still has a video not watched
    today = None
    for i, d in enumerate(days):
        if any(not prog.get(it["id"], {}).get("watched") for it in d["items"]):
            today = i
            break
    try:
        sync = json.loads((ROOT / "temp" / "course" / "sync.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        sync = None
    return {"videos": vids, "planned": planned, "days": days, "topics": topic_list,
            "progress": prog, "today": today, "sync": sync, "generated": int(time.time())}


# ---------------------------------------------------------------- posters
def poster_path(topic, vid):
    src = ROOT / topic / f"{vid}.mp4"
    if not src.exists():
        return None
    out = POSTERS / topic / f"{vid}.jpg"
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return out
    if not shutil.which("ffmpeg"):
        return None
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "4", "-i", str(src),
                    "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "4", str(out)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return out if out.exists() else None


# ---------------------------------------------------------------- http
class Handler(BaseHTTPRequestHandler):
    server_version = "ProgressiveLearning/1.0"

    def log_message(self, fmt, *args):  # quiet: only errors
        if args and str(args[1]).startswith(("4", "5")):
            sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))

    # helpers
    def send_json(self, obj, status=200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, ctype=None, cache="no-cache"):
        size = path.stat().st_size
        ctype = ctype or mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        start, end = 0, size - 1
        rng = self.headers.get("Range")
        status = 200
        if rng:
            m = re.match(r"bytes=(\d*)-(\d*)$", rng.strip())
            if not m or (not m.group(1) and not m.group(2)):
                self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                return
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            else:                                   # suffix range: last N bytes
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            status = 206
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", cache)
        self.send_header("Content-Length", str(end - start + 1))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            try:
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
                pass                                # browser seeked / closed: normal

    def safe(self, base, *parts):
        p = (base.joinpath(*parts)).resolve()
        return p if (p == base or base in p.parents) and p.is_file() else None

    # routes
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path in ("/", "/index.html"):
            return self.send_file(WEB / "index.html", "text/html; charset=utf-8")
        if path.startswith("/static/"):
            f = self.safe(WEB, path[len("/static/"):])
            return self.send_file(f) if f else self.send_error(404)
        if path == "/api/library":
            return self.send_json(library())
        if path == "/api/whoami":          # local server: no key needed, progress is server-side
            return self.send_json({"auth_required": False, "authed": True})
        if path == "/api/progress":
            return self.send_json(load_progress())
        m = re.match(r"^/media/([A-Za-z0-9_\-]+)/([A-Za-z0-9_\-]+\.mp4)$", path)
        if m and m.group(1) not in SKIP_DIRS:
            f = self.safe(ROOT, m.group(1), m.group(2))
            return self.send_file(f, "video/mp4") if f else self.send_error(404)
        m = re.match(r"^/poster/([A-Za-z0-9_\-]+)/([A-Za-z0-9_\-]+)\.jpg$", path)
        if m and m.group(1) not in SKIP_DIRS:
            f = poster_path(m.group(1), m.group(2))
            return self.send_file(f, "image/jpeg", "max-age=3600") if f else self.send_error(404)
        m = re.match(r"^/api/(transcript|slides)/([A-Za-z0-9_\-]+)/([A-Za-z0-9_\-]+)$", path)
        if m:
            f = self.safe(ROOT / "src", m.group(2), m.group(3), m.group(1) + ".md")
            if not f:
                return self.send_error(404)
            body = f.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/markdown; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        self.send_error(404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/progress":
            return self.send_error(404)
        host = self.headers.get("Host")             # Caddy passes the public Host through
        if self.headers.get("Origin") not in (None, f"http://{host}", f"https://{host}"):
            return self.send_error(403)             # only the page itself may write
        try:
            n = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(min(n, 65536)) or b"{}")
            vid = str(body["id"])
            if not ID_RE.match(vid):
                raise ValueError("bad id")
        except (ValueError, KeyError, TypeError):
            return self.send_json({"error": "bad request"}, 400)
        with _lock:
            data = load_progress()
            rec = data.get(vid, {})
            if "watched" in body:
                rec["watched"] = bool(body["watched"])
                rec["watched_at"] = int(time.time()) if rec["watched"] else None
            if "position" in body:
                rec["position"] = max(0.0, float(body["position"]))
            if "duration" in body:
                rec["duration"] = max(0.0, float(body["duration"]))
            rec["updated"] = int(time.time())
            data[vid] = rec
            save_progress(data)
        self.send_json({"ok": True, "record": rec})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8377)
    a = ap.parse_args()
    if sys.stdout is None or sys.stderr is None:       # started by pythonw (autostart)
        log = ROOT / "temp" / "course" / "server.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        sys.stdout = sys.stderr = open(log, "a", encoding="utf-8", buffering=1)
    mimetypes.add_type("text/javascript", ".js")
    mimetypes.add_type("text/css", ".css")
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    srv.daemon_threads = True
    print(f"Progressive Learning course: http://{a.host}:{a.port}/  (root {ROOT})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
