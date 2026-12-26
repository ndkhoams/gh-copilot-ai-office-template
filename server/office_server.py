#!/usr/bin/env python3
"""office-server tham chiếu: bảng việc + context + kho file cho văn phòng AI.

Chỉ dùng thư viện chuẩn Python 3.10+ (không cần cài thêm gói), SQLite cho
dữ liệu, một thư mục file cho kho dùng chung. Hợp đồng API: server/README.md.

Cấu hình qua biến môi trường (đặt trong .env trên máy chủ, không commit):
  OFFICE_HOST      địa chỉ nghe, mặc định 127.0.0.1 — khi chạy thật đặt
                   địa chỉ Tailscale của máy chủ, KHÔNG mở ra internet.
  OFFICE_PORT      mặc định 5050
  OFFICE_DATA_DIR  mặc định ./data (vùng người dùng, update không chạm)
  OFFICE_LEAD_IDS  danh sách ID điều phối được đóng done, cách nhau dấu
                   phẩy, mặc định LEAD-01
"""
import hashlib
import json
import os
import re
import sqlite3
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

AGENT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{1,31}$")
TASK_STATUSES = ("open", "doing", "review", "blocked", "done", "cancelled")
REPORT_STATUSES = ("review", "blocked", "done", "cancelled")


def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


class Office:
    def __init__(self, data_dir, lead_ids):
        self.data_dir = Path(data_dir)
        self.files_dir = self.data_dir / "files"
        self.files_dir.mkdir(parents=True, exist_ok=True)
        self.lead_ids = set(lead_ids)
        self.lock = threading.Lock()
        self.db = sqlite3.connect(self.data_dir / "office.sqlite3",
                                  check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        with self.lock, self.db:
            self.db.executescript("""
            CREATE TABLE IF NOT EXISTS agents(
              name TEXT PRIMARY KEY, kind TEXT NOT NULL DEFAULT '',
              status TEXT NOT NULL DEFAULT 'online', note TEXT NOT NULL DEFAULT '',
              quota TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL,
              last_seen TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS tasks(
              id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
              detail TEXT NOT NULL DEFAULT '', assignee TEXT NOT NULL DEFAULT '',
              created_by TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'open',
              result TEXT NOT NULL DEFAULT '', job TEXT NOT NULL DEFAULT '',
              created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS context(
              key TEXT PRIMARY KEY, title TEXT NOT NULL DEFAULT '',
              body TEXT NOT NULL DEFAULT '', updated_by TEXT NOT NULL DEFAULT '',
              updated_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS events(
              id INTEGER PRIMARY KEY AUTOINCREMENT, type TEXT NOT NULL,
              task_id INTEGER, agent TEXT NOT NULL DEFAULT '',
              detail TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS file_metadata(
              path TEXT PRIMARY KEY, agent TEXT NOT NULL DEFAULT '',
              modified_at TEXT NOT NULL, sha256 TEXT NOT NULL);
            """)
            # migration idempotent cho DB cũ (chỉ thêm cột, không đổi dữ liệu)
            cols = {r[1] for r in self.db.execute("PRAGMA table_info(tasks)")}
            if "job" not in cols:
                self.db.execute(
                    "ALTER TABLE tasks ADD COLUMN job TEXT NOT NULL DEFAULT ''")

    def _event(self, type_, task_id=None, agent="", detail=""):
        self.db.execute(
            "INSERT INTO events(type,task_id,agent,detail,created_at) VALUES(?,?,?,?,?)",
            (type_, task_id, agent, detail, now_iso()))

    # ---- agents ----
    def register(self, name, kind):
        if not AGENT_ID_RE.match(name or ""):
            raise ApiError(400, "name không hợp lệ (dạng LEAD-01, BUILD-01...)")
        with self.lock, self.db:
            self.db.execute(
                "INSERT INTO agents(name,kind,created_at,last_seen) VALUES(?,?,?,?) "
                "ON CONFLICT(name) DO UPDATE SET kind=excluded.kind,last_seen=excluded.last_seen",
                (name, kind or "", now_iso(), now_iso()))
        return {"ok": True, "name": name}

    def heartbeat(self, name, status, note, quota):
        if not AGENT_ID_RE.match(name or ""):
            raise ApiError(400, "name không hợp lệ")
        with self.lock, self.db:
            cur = self.db.execute(
                "UPDATE agents SET status=?,note=?,quota=?,last_seen=? WHERE name=?",
                (status or "online", note or "", quota or "", now_iso(), name))
            if cur.rowcount == 0:  # chưa đăng ký thì tự đăng ký
                self.db.execute(
                    "INSERT INTO agents(name,status,note,quota,created_at,last_seen) "
                    "VALUES(?,?,?,?,?,?)",
                    (name, status or "online", note or "", quota or "",
                     now_iso(), now_iso()))
        return {"ok": True}

    def list_agents(self):
        with self.lock:
            rows = self.db.execute("SELECT * FROM agents ORDER BY name").fetchall()
        return {"agents": [dict(r) for r in rows]}

    # ---- tasks ----
    def create_task(self, title, detail, assignee, created_by, job=""):
        if not (title or "").strip():
            raise ApiError(400, "thiếu title")
        with self.lock, self.db:
            cur = self.db.execute(
                "INSERT INTO tasks(title,detail,assignee,created_by,job,created_at,updated_at) "
                "VALUES(?,?,?,?,?,?,?)",
                (title, detail or "", assignee or "", created_by or "",
                 job or "", now_iso(), now_iso()))
            task_id = cur.lastrowid
            self._event("task_created", task_id, created_by or "", title)
        return {"ok": True, "id": task_id, "status": "open"}

    def list_tasks(self, status=None, job=None):
        if status and status not in TASK_STATUSES:
            raise ApiError(400, f"status phải thuộc {TASK_STATUSES}")
        clauses, params = [], []
        if status:
            clauses.append("status=?")
            params.append(status)
        if job:
            clauses.append("job=?")
            params.append(job)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        with self.lock:
            rows = self.db.execute(
                f"SELECT * FROM tasks{where} ORDER BY id", params).fetchall()
        return {"tasks": [dict(r) for r in rows]}

    def _task(self, task_id):
        row = self.db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            raise ApiError(404, f"không có việc #{task_id}")
        return row

    def claim(self, task_id, agent):
        if not AGENT_ID_RE.match(agent or ""):
            raise ApiError(400, "agent không hợp lệ")
        with self.lock, self.db:
            task = self._task(task_id)
            if task["assignee"] and task["assignee"] != agent:
                raise ApiError(403, f"việc #{task_id} giao cho {task['assignee']}, "
                                    f"không phải {agent}")
            if task["status"] != "open":
                raise ApiError(409, f"việc #{task_id} đang {task['status']}, không claim được")
            self.db.execute(
                "UPDATE tasks SET assignee=?,status='doing',updated_at=? WHERE id=?",
                (agent, now_iso(), task_id))
            self._event("task_claimed", task_id, agent)
        return {"ok": True, "id": task_id, "status": "doing", "assignee": agent}

    def report(self, task_id, agent, status, result):
        if status not in REPORT_STATUSES:
            raise ApiError(400, f"status báo cáo phải thuộc {REPORT_STATUSES}")
        with self.lock, self.db:
            task = self._task(task_id)
            if status in ("done", "cancelled") and agent not in self.lead_ids:
                raise ApiError(403, "chỉ điều phối (LEAD) mới đóng done/hủy việc; "
                                    "nhân viên báo review chờ duyệt")
            if status not in ("done", "cancelled") and task["assignee"] != agent:
                raise ApiError(403, f"việc #{task_id} giao cho {task['assignee']}, "
                                    f"không phải {agent}")
            self.db.execute(
                "UPDATE tasks SET status=?,result=?,updated_at=? WHERE id=?",
                (status, result or "", now_iso(), task_id))
            self._event(f"task_{status}", task_id, agent, (result or "")[:200])
        return {"ok": True, "id": task_id, "status": status}

    # ---- context ----
    def list_context(self):
        with self.lock:
            rows = self.db.execute(
                "SELECT key,title,updated_at,updated_by FROM context ORDER BY key").fetchall()
        return {"context": [dict(r) for r in rows]}

    def get_context(self, key):
        with self.lock:
            row = self.db.execute("SELECT * FROM context WHERE key=?", (key,)).fetchone()
        if row is None:
            raise ApiError(404, f"không có context {key}")
        return dict(row)

    def put_context(self, key, title, body, agent):
        if not re.match(r"^[A-Za-z0-9][A-Za-z0-9_-]*$", key or ""):
            raise ApiError(400, "key không hợp lệ")
        with self.lock, self.db:
            self.db.execute(
                "INSERT INTO context(key,title,body,updated_by,updated_at) VALUES(?,?,?,?,?) "
                "ON CONFLICT(key) DO UPDATE SET title=excluded.title,body=excluded.body,"
                "updated_by=excluded.updated_by,updated_at=excluded.updated_at",
                (key, title or key, body or "", agent or "", now_iso()))
            self._event("context_updated", None, agent or "", key)
        return {"ok": True, "key": key}

    # ---- files ----
    def _file_path(self, rel):
        rel = unquote(rel or "").lstrip("/")
        if not rel or "\x00" in rel:
            raise ApiError(400, "đường dẫn file trống")
        path = (self.files_dir / rel).resolve()
        if self.files_dir.resolve() not in path.parents and path != self.files_dir.resolve():
            raise ApiError(400, "đường dẫn thoát khỏi kho file")
        return path

    def list_files(self):
        files = []
        root = self.files_dir.resolve()
        with self.lock:
            metadata = {r["path"]: r for r in self.db.execute(
                "SELECT path,agent,modified_at,sha256 FROM file_metadata").fetchall()}
            for p in sorted(self.files_dir.rglob("*")):
                resolved = p.resolve()
                if p.is_symlink() or not p.is_file() or root not in resolved.parents:
                    continue
                data = p.read_bytes()
                stat = p.stat()
                path_key = p.relative_to(self.files_dir).as_posix()
                digest = hashlib.sha256(data).hexdigest()
                recorded = metadata.get(path_key)
                is_recorded_content = recorded and recorded["sha256"] == digest
                files.append({
                    "path": path_key,
                    "size": stat.st_size,
                    "modified_at": (recorded["modified_at"] if is_recorded_content
                                    else datetime.fromtimestamp(
                                        stat.st_mtime, timezone.utc).astimezone().isoformat(
                                            timespec="seconds")),
                    "sha256": digest,
                    "agent": recorded["agent"] if is_recorded_content else "",
                })
        return {"files": files}

    def read_file(self, rel):
        path = self._file_path(rel)
        if not path.is_file():
            raise ApiError(404, f"không có file {rel}")
        return path.read_bytes()

    def write_file(self, rel, data, agent):
        if not agent:
            raise ApiError(400, "thiếu header X-Agent")
        path = self._file_path(rel)
        modified_at = now_iso()
        digest = hashlib.sha256(data).hexdigest()
        path_key = path.relative_to(self.files_dir.resolve()).as_posix()
        with self.lock, self.db:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            self.db.execute(
                "INSERT INTO file_metadata(path,agent,modified_at,sha256) VALUES(?,?,?,?) "
                "ON CONFLICT(path) DO UPDATE SET agent=excluded.agent,"
                "modified_at=excluded.modified_at,sha256=excluded.sha256",
                (path_key, agent, modified_at, digest))
            self._event("file_written", None, agent, rel)
        return {"ok": True, "path": rel, "size": len(data),
                "modified_at": modified_at, "sha256": digest, "agent": agent}

    # ---- events (long-poll) ----
    def events_since(self, since, agent=None):
        with self.lock:
            rows = self.db.execute(
                "SELECT e.*, t.assignee AS task_assignee FROM events e "
                "LEFT JOIN tasks t ON t.id=e.task_id WHERE e.id>? ORDER BY e.id",
                (since,)).fetchall()
        events = [dict(r) for r in rows]
        if agent:  # chỉ sự kiện liên quan tới mình hoặc không gắn việc cụ thể
            events = [e for e in events
                      if e["task_assignee"] in (None, "", agent) or e["agent"] == agent]
        last = events[-1]["id"] if events else since
        return {"events": events, "last_id": last}

    def wait_events(self, since, timeout, agent=None):
        deadline = time.monotonic() + max(0.0, min(timeout, 60.0))
        while True:
            result = self.events_since(since, agent)
            if result["events"] or time.monotonic() >= deadline:
                return result
            time.sleep(0.25)


class ApiError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


def make_handler(office):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):  # giữ log gọn
            pass

        def _send(self, code, body, content_type="application/json"):
            if isinstance(body, (dict, list)):
                body = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _json_body(self):
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                return json.loads(raw or b"{}")
            except json.JSONDecodeError:
                raise ApiError(400, "body không phải JSON hợp lệ")

        def _dispatch(self, method):
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            query = {k: v[0] for k, v in parse_qs(parsed.query).items()}
            agent_header = self.headers.get("X-Agent", "")
            try:
                if method == "GET" and path == "/api/health":
                    return self._send(200, {"ok": True, "service": "ai-office"})
                if method == "POST" and path == "/api/agents/register":
                    b = self._json_body()
                    return self._send(200, office.register(b.get("name"), b.get("kind")))
                if method == "POST" and path == "/api/agents/heartbeat":
                    b = self._json_body()
                    return self._send(200, office.heartbeat(
                        b.get("name"), b.get("status"), b.get("note"), b.get("quota")))
                if method == "GET" and path == "/api/agents":
                    return self._send(200, office.list_agents())
                if method == "GET" and path == "/api/tasks":
                    return self._send(200, office.list_tasks(
                        query.get("status"), query.get("job")))
                if method == "POST" and path == "/api/tasks":
                    b = self._json_body()
                    return self._send(201, office.create_task(
                        b.get("title"), b.get("detail"), b.get("assignee"),
                        b.get("created_by"), b.get("job")))
                m = re.match(r"^/api/tasks/(\d+)/(claim|report)$", path)
                if method == "POST" and m:
                    b = self._json_body()
                    if m.group(2) == "claim":
                        return self._send(200, office.claim(int(m.group(1)), b.get("agent")))
                    return self._send(200, office.report(
                        int(m.group(1)), b.get("agent"), b.get("status"), b.get("result")))
                if method == "GET" and path == "/api/context":
                    return self._send(200, office.list_context())
                m = re.match(r"^/api/context/([^/]+)$", path)
                if m and method == "GET":
                    return self._send(200, office.get_context(unquote(m.group(1))))
                if m and method == "PUT":
                    b = self._json_body()
                    return self._send(200, office.put_context(
                        unquote(m.group(1)), b.get("title"), b.get("body"),
                        b.get("agent") or agent_header))
                if method == "GET" and path == "/api/files":
                    return self._send(200, office.list_files())
                if path.startswith("/api/files/"):
                    rel = path[len("/api/files/"):]
                    if method == "GET":
                        return self._send(200, office.read_file(rel),
                                          "application/octet-stream")
                    if method == "PUT":
                        length = int(self.headers.get("Content-Length") or 0)
                        data = self.rfile.read(length) if length else b""
                        return self._send(200, office.write_file(rel, data, agent_header))
                if method == "GET" and path == "/api/events":
                    since = int(query.get("since") or 0)
                    timeout = float(query.get("timeout") or 0)
                    return self._send(200, office.wait_events(
                        since, timeout, query.get("agent")))
                raise ApiError(404, f"không có endpoint {method} {path}")
            except ApiError as e:
                return self._send(e.code, {"error": e.message})
            except (ValueError, BrokenPipeError) as e:
                return self._send(400, {"error": str(e)})

        def do_GET(self):
            self._dispatch("GET")

        def do_POST(self):
            self._dispatch("POST")

        def do_PUT(self):
            self._dispatch("PUT")

    return Handler


def make_server(host, port, data_dir, lead_ids):
    office = Office(data_dir, lead_ids)
    return ThreadingHTTPServer((host, port), make_handler(office))


def main():
    host = os.environ.get("OFFICE_HOST", "127.0.0.1")
    port = int(os.environ.get("OFFICE_PORT", "5050"))
    data_dir = os.environ.get("OFFICE_DATA_DIR", "data")
    lead_ids = [s.strip() for s in
                os.environ.get("OFFICE_LEAD_IDS", "LEAD-01").split(",") if s.strip()]
    server = make_server(host, port, data_dir, lead_ids)
    print(f"ai-office nghe tại http://{host}:{port} (data={data_dir}, lead={lead_ids})",
          flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
