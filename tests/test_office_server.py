#!/usr/bin/env python3
"""Test chấp nhận (mục 10 thiết kế): vòng đời việc, chống ghi đè, long-poll.

Chạy: python3 -m unittest discover -s tests -v
"""
import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "server"))
import office_server  # noqa: E402


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.server = office_server.make_server(
            "127.0.0.1", 0, Path(cls.tmp.name) / "data", ["LEAD-01"])
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.tmp.cleanup()

    def call(self, method, path, body=None, headers=None, raw=False):
        data = None
        hdrs = dict(headers or {})
        if body is not None:
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            hdrs.setdefault("Content-Type", "application/json")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}", data=data, headers=hdrs,
            method=method)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                payload = resp.read()
                return resp.status, payload if raw else json.loads(payload or b"{}")
        except urllib.error.HTTPError as e:
            payload = e.read()
            return e.code, payload if raw else json.loads(payload or b"{}")

    def test_01_health_register_heartbeat(self):
        code, body = self.call("GET", "/api/health")
        self.assertEqual((code, body["ok"]), (200, True))
        for name, kind in [("LEAD-01", "generic-cli"), ("BUILD-01", "generic-cli")]:
            code, _ = self.call("POST", "/api/agents/register",
                                {"name": name, "kind": kind})
            self.assertEqual(code, 200)
        code, _ = self.call("POST", "/api/agents/heartbeat",
                            {"name": "BUILD-01", "status": "online",
                             "note": "sẵn sàng", "quota": "còn 90%"})
        self.assertEqual(code, 200)
        code, body = self.call("GET", "/api/agents")
        self.assertEqual({a["name"] for a in body["agents"]},
                         {"LEAD-01", "BUILD-01"})

    def test_02_task_lifecycle_and_permissions(self):
        code, body = self.call("POST", "/api/tasks",
                               {"title": "Việc thử", "detail": "chi tiết",
                                "assignee": "BUILD-01", "created_by": "LEAD-01"})
        self.assertEqual(code, 201)
        tid = body["id"]
        # Claim sai người bị từ chối.
        code, _ = self.call("POST", f"/api/tasks/{tid}/claim", {"agent": "REVIEW-01"})
        self.assertEqual(code, 403)
        code, body = self.call("POST", f"/api/tasks/{tid}/claim", {"agent": "BUILD-01"})
        self.assertEqual((code, body["status"]), (200, "doing"))
        # Nhân viên tự đóng done bị từ chối; báo review thì được.
        code, _ = self.call("POST", f"/api/tasks/{tid}/report",
                            {"agent": "BUILD-01", "status": "done", "result": "xong"})
        self.assertEqual(code, 403)
        code, body = self.call("POST", f"/api/tasks/{tid}/report",
                               {"agent": "BUILD-01", "status": "review",
                                "result": "bằng chứng: test PASS"})
        self.assertEqual((code, body["status"]), (200, "review"))
        # LEAD duyệt đóng.
        code, body = self.call("POST", f"/api/tasks/{tid}/report",
                               {"agent": "LEAD-01", "status": "done",
                                "result": "đã kiểm chứng"})
        self.assertEqual((code, body["status"]), (200, "done"))
        code, body = self.call("GET", "/api/tasks?status=done")
        self.assertIn(tid, [t["id"] for t in body["tasks"]])

    def test_02b_job_grouping_and_cancel(self):
        # Việc thuộc cùng một job (chuỗi Người giao -> Người làm -> Check).
        ids = []
        for title, assignee in [("Viết SPEC", "ARCH-01"),
                                ("Thi công", "BUILD-01"),
                                ("Review độc lập", "REVIEW-01")]:
            code, body = self.call("POST", "/api/tasks",
                                   {"title": title, "assignee": assignee,
                                    "created_by": "LEAD-01", "job": "job-mau"})
            self.assertEqual(code, 201)
            ids.append(body["id"])
        code, body = self.call("GET", "/api/tasks?job=job-mau")
        self.assertEqual([t["id"] for t in body["tasks"]], ids)
        # Chuyển người làm: LEAD hủy việc cũ, nhân viên không tự hủy được.
        code, _ = self.call("POST", f"/api/tasks/{ids[1]}/report",
                            {"agent": "BUILD-01", "status": "cancelled",
                             "result": "tự hủy"})
        self.assertEqual(code, 403)
        code, body = self.call("POST", f"/api/tasks/{ids[1]}/report",
                               {"agent": "LEAD-01", "status": "cancelled",
                                "result": "chuyển người, tránh trùng task"})
        self.assertEqual((code, body["status"]), (200, "cancelled"))
        code, body = self.call("GET", "/api/tasks?status=cancelled")
        self.assertIn(ids[1], [t["id"] for t in body["tasks"]])

    def test_02c_worker_can_claim_unassigned_task_once(self):
        code, body = self.call("POST", "/api/tasks",
                               {"title": "Việc trong queue", "created_by": "LEAD-01"})
        self.assertEqual(code, 201)
        tid = body["id"]
        code, body = self.call("POST", f"/api/tasks/{tid}/claim",
                               {"agent": "BUILD-01"})
        self.assertEqual((code, body["status"], body["assignee"]),
                         (200, "doing", "BUILD-01"))
        code, _ = self.call("POST", f"/api/tasks/{tid}/claim",
                            {"agent": "REVIEW-01"})
        self.assertEqual(code, 403)

    def test_02d_auto_assignment_and_after_dependency(self):
        for name in ("POOL-A", "POOL-B"):
            code, _ = self.call("POST", "/api/agents/register",
                                {"name": name, "kind": "worker"})
            self.assertEqual(code, 200)
        for suffix in ("one", "two"):
            code, _ = self.call("POST", "/api/tasks",
                                {"title": f"Việc tải POOL-A {suffix}",
                                 "assignee": "POOL-A", "force": True})
            self.assertEqual(code, 201)
        code, body = self.call("POST", "/api/tasks",
                               {"title": "Việc tự giao", "assignee": "auto",
                                "force": True})
        self.assertEqual((code, body["assignee"]), (201, "POOL-B"))
        code, reviewed = self.call("POST", "/api/tasks",
                                   {"title": "Việc tự giao có reviewer",
                                    "assignee": "auto", "reviewer": "POOL-B",
                                    "force": True})
        self.assertEqual(code, 201)
        self.assertNotEqual(reviewed["assignee"], "POOL-B")

        code, parent = self.call("POST", "/api/tasks",
                                 {"title": "Việc cha phụ thuộc", "assignee": "POOL-A",
                                  "force": True})
        self.assertEqual(code, 201)
        code, child = self.call("POST", "/api/tasks",
                                {"title": "Việc con phụ thuộc", "assignee": "auto",
                                 "after": parent["id"], "force": True})
        self.assertEqual((code, child["assignee"]), (201, "auto"))
        code, _ = self.call("POST", f"/api/tasks/{child['id']}/claim",
                            {"agent": "POOL-B"})
        self.assertEqual(code, 409)
        code, result = self.call("POST", f"/api/tasks/{parent['id']}/report",
                                 {"agent": "LEAD-01", "status": "done",
                                  "result": "đã kiểm chứng"})
        self.assertEqual((code, result["status"]), (200, "done"))
        code, tasks = self.call("GET", "/api/tasks")
        child_task = next(t for t in tasks["tasks"] if t["id"] == child["id"])
        self.assertNotEqual(child_task["assignee"], "auto")
        self.assertEqual(child_task["after_task_id"], parent["id"])

    def test_02e_duplicate_merge_force_and_reopen_blocked(self):
        code, original = self.call("POST", "/api/tasks",
                                   {"title": "Yêu cầu bổ sung",
                                    "detail": "phạm vi ban đầu",
                                    "assignee": "BUILD-01", "force": True})
        self.assertEqual(code, 201)
        code, merged = self.call("POST", "/api/tasks",
                                 {"title": "  YÊU CẦU   bổ sung ",
                                  "detail": "mục bổ sung"})
        self.assertEqual((code, merged["id"], merged["merged"]),
                         (200, original["id"], True))
        code, tasks = self.call("GET", "/api/tasks")
        task = next(t for t in tasks["tasks"] if t["id"] == original["id"])
        self.assertIn("[Bổ sung]\nmục bổ sung", task["detail"])
        code, separate = self.call("POST", "/api/tasks",
                                   {"title": "Yêu cầu bổ sung", "force": True})
        self.assertEqual((code, separate["merged"]), (201, False))

        code, _ = self.call("POST", f"/api/tasks/{original['id']}/report",
                            {"agent": "BUILD-01", "status": "blocked",
                             "result": "đang chờ đầu vào"})
        self.assertEqual(code, 200)
        code, _ = self.call("POST", f"/api/tasks/{original['id']}/report",
                            {"agent": "BUILD-01", "status": "open",
                             "result": "tự mở lại"})
        self.assertEqual(code, 403)
        code, reopened = self.call("POST", f"/api/tasks/{original['id']}/report",
                                   {"agent": "LEAD-01", "status": "open",
                                    "result": "đã gỡ kẹt, tiếp tục trong task cũ"})
        self.assertEqual((code, reopened["status"]), (200, "open"))
        self.call("POST", f"/api/tasks/{original['id']}/report",
                  {"agent": "BUILD-01", "status": "blocked",
                   "result": "kẹt lại để kiểm tra gộp"})
        code, reopened_duplicate = self.call(
            "POST", "/api/tasks",
            {"title": "Yêu cầu bổ sung", "detail": "tiếp tục từ cùng task"})
        self.assertEqual((code, reopened_duplicate["id"],
                          reopened_duplicate["status"], reopened_duplicate["merged"]),
                         (200, original["id"], "open", True))
        code, all_tasks = self.call("GET", "/api/tasks")
        original_task = next(t for t in all_tasks["tasks"]
                             if t["id"] == original["id"])
        self.assertIn("[Bổ sung]", original_task["detail"])

    def test_02f_pin_and_auto_reassignment(self):
        code, created = self.call("POST", "/api/tasks",
                                  {"title": "Task giữ người", "assignee": "BUILD-01",
                                   "pin": True, "force": True})
        self.assertEqual((code, created["pinned"]), (201, True))
        code, assigned = self.call("POST", f"/api/tasks/{created['id']}/assign",
                                   {"agent": "LEAD-01", "assignee": "auto",
                                    "pin": False, "after": None})
        self.assertEqual((code, assigned["pinned"]), (200, False))
        self.assertNotEqual(assigned["assignee"], "auto")

    def test_02g_reviewer_decides_on_same_task(self):
        code, created = self.call("POST", "/api/tasks",
                                  {"title": "Task review nội bộ",
                                   "assignee": "BUILD-01",
                                   "reviewer": "REVIEW-01", "force": True})
        self.assertEqual((code, created["reviewer"]), (201, "REVIEW-01"))
        code, _ = self.call("POST", f"/api/tasks/{created['id']}/claim",
                            {"agent": "BUILD-01"})
        self.assertEqual(code, 200)
        code, _ = self.call("POST", f"/api/tasks/{created['id']}/report",
                            {"agent": "BUILD-01", "status": "review",
                             "result": "bằng chứng bản đầu"})
        self.assertEqual(code, 200)
        code, _ = self.call("POST", f"/api/tasks/{created['id']}/review",
                            {"agent": "BUILD-01", "decision": "approved",
                             "result": "không phải reviewer"})
        self.assertEqual(code, 403)
        code, _ = self.call("POST", f"/api/tasks/{created['id']}/report",
                            {"agent": "LEAD-01", "status": "done",
                             "result": "chưa có review độc lập"})
        self.assertEqual(code, 409)
        code, rejected = self.call("POST", f"/api/tasks/{created['id']}/review",
                                   {"agent": "REVIEW-01", "decision": "rejected",
                                    "result": "thiếu một trường hợp biên"})
        self.assertEqual((code, rejected["status"]), (200, "doing"))
        code, _ = self.call("POST", f"/api/tasks/{created['id']}/report",
                            {"agent": "BUILD-01", "status": "review",
                             "result": "đã bổ sung trường hợp biên"})
        self.assertEqual(code, 200)
        code, approved = self.call("POST", f"/api/tasks/{created['id']}/review",
                                   {"agent": "REVIEW-01", "decision": "approved",
                                    "result": "đạt"})
        self.assertEqual((code, approved["status"]), (200, "review"))
        code, done = self.call("POST", f"/api/tasks/{created['id']}/report",
                               {"agent": "LEAD-01", "status": "done",
                                "result": "đã kiểm chứng"})
        self.assertEqual((code, done["status"]), (200, "done"))
        code, tasks = self.call("GET", "/api/tasks")
        task = next(t for t in tasks["tasks"] if t["id"] == created["id"])
        self.assertEqual(task["review_decision"], "approved")
        self.assertEqual(task["review_result"], "đạt")

    def test_02h_auto_assignment_waits_without_workers_and_warns_when_unavailable(self):
        data_dir = Path(self.tmp.name) / "empty-office"
        office = office_server.Office(data_dir, ["LEAD-01"])
        try:
            result = office.create_task("Task chờ worker", "", "auto",
                                        "LEAD-01", force=True)
            self.assertEqual(result["assignee"], "auto")
            event = office.db.execute(
                "SELECT type,task_id FROM events ORDER BY id DESC LIMIT 1"
            ).fetchone()
            self.assertEqual((event["type"], event["task_id"]),
                             ("task_ready_unassigned", result["id"]))
            lead_events = office.events_since(0, "LEAD-01")["events"]
            self.assertTrue(any(item["task_id"] == result["id"]
                                for item in lead_events))
            office.register("REST-01", "worker")
            office.heartbeat("REST-01", "resting", "", "")
            office.register("IDLE-01", "worker")
            assigned = office.create_task("Task worker nghỉ", "", "auto",
                                          "LEAD-01", force=True)
            self.assertEqual(assigned["assignee"], "IDLE-01")
            office.heartbeat("IDLE-01", "resting", "", "")
            fallback = office.create_task("Task mọi worker nghỉ", "", "auto",
                                          "LEAD-01", force=True)
            self.assertIn(fallback["assignee"], ("IDLE-01", "REST-01"))
            warning = office.db.execute(
                "SELECT type FROM events WHERE task_id=? ORDER BY id DESC LIMIT 1",
                (fallback["id"],)).fetchone()
            self.assertEqual(warning["type"], "task_auto_assignment_warning")
        finally:
            office.db.close()

    def test_02i_reviewer_events_and_terminal_task_protection(self):
        code, created = self.call(
            "POST", "/api/tasks",
            {"title": "Task reviewer được đánh thức", "assignee": "BUILD-01",
             "reviewer": "REVIEW-01", "force": True})
        self.assertEqual(code, 201)
        code, _ = self.call("POST", f"/api/tasks/{created['id']}/report",
                            {"agent": "BUILD-01", "status": "review",
                             "result": "đã nộp"})
        self.assertEqual(code, 200)
        code, event_result = self.call(
            "GET", "/api/events?since=0&agent=REVIEW-01")
        self.assertEqual(code, 200)
        self.assertTrue(any(event["task_id"] == created["id"]
                            for event in event_result["events"]))
        code, _ = self.call("POST", f"/api/tasks/{created['id']}/report",
                            {"agent": "LEAD-01", "status": "done",
                             "result": "đã duyệt"})
        self.assertEqual(code, 409)

        code, terminal = self.call(
            "POST", "/api/tasks",
            {"title": "Task đã đóng không bị ghi đè", "assignee": "BUILD-01",
             "force": True})
        self.assertEqual(code, 201)
        code, _ = self.call("POST", f"/api/tasks/{terminal['id']}/report",
                            {"agent": "LEAD-01", "status": "done",
                             "result": "đóng"})
        self.assertEqual(code, 200)
        for status in ("review", "blocked"):
            code, _ = self.call(
                "POST", f"/api/tasks/{terminal['id']}/report",
                {"agent": "BUILD-01", "status": status, "result": "ghi đè"})
            self.assertEqual(code, 409)

    def test_02j_assign_rejects_reviewer_and_review_duplicate_warns(self):
        code, created = self.call(
            "POST", "/api/tasks",
            {"title": "Task không giao reviewer làm", "assignee": "BUILD-01",
             "reviewer": "REVIEW-01", "force": True})
        self.assertEqual(code, 201)
        code, _ = self.call(
            "POST", f"/api/tasks/{created['id']}/assign",
            {"agent": "LEAD-01", "assignee": "REVIEW-01"})
        self.assertEqual(code, 409)
        self.call("POST", f"/api/tasks/{created['id']}/report",
                  {"agent": "BUILD-01", "status": "review", "result": "nộp"})
        code, duplicate = self.call(
            "POST", "/api/tasks",
            {"title": "Task không giao reviewer làm"})
        self.assertEqual(code, 201)
        self.assertEqual(duplicate["duplicate_in_review"], created["id"])
        self.assertIn("warning", duplicate)

    def test_03_context_and_files(self):
        code, _ = self.call("PUT", "/api/context/quy-tac",
                            {"title": "Quy tắc", "body": "nội dung",
                             "agent": "LEAD-01"})
        self.assertEqual(code, 200)
        code, body = self.call("GET", "/api/context/quy-tac")
        self.assertEqual(body["body"], "nội dung")
        payload = b"ket qua"
        code, body = self.call("PUT", "/api/files/work/BUILD-01/ket-qua.md",
                               payload, headers={"X-Agent": "BUILD-01"})
        self.assertEqual((code, body["size"], body["agent"]), (200, 7, "BUILD-01"))
        self.assertEqual(body["sha256"], hashlib.sha256(payload).hexdigest())
        self.assertTrue(body["modified_at"])
        modified_at = body["modified_at"]
        code, body = self.call("GET", "/api/files")
        entry = next(f for f in body["files"]
                     if f["path"] == "work/BUILD-01/ket-qua.md")
        self.assertEqual(entry["sha256"], hashlib.sha256(payload).hexdigest())
        self.assertEqual(entry["agent"], "BUILD-01")
        self.assertEqual(entry["modified_at"], modified_at)
        code, payload = self.call("GET", "/api/files/work/BUILD-01/ket-qua.md",
                                  raw=True)
        self.assertEqual(payload, b"ket qua")
        # Chặn thoát khỏi kho file.
        code, _ = self.call("PUT", "/api/files/../thoat.txt", b"x",
                            headers={"X-Agent": "BUILD-01"})
        self.assertIn(code, (400, 404))

    def test_04_long_poll_wakes_on_new_task(self):
        code, body = self.call("GET", "/api/events?since=0&timeout=0&agent=BUILD-01")
        since = body["last_id"]
        result = {}

        def poll():
            start = time.monotonic()
            code, body = self.call(
                "GET", f"/api/events?since={since}&timeout=10&agent=BUILD-01")
            result.update(code=code, body=body, elapsed=time.monotonic() - start)

        thread = threading.Thread(target=poll)
        thread.start()
        time.sleep(0.5)
        self.call("POST", "/api/tasks",
                  {"title": "Việc đánh thức", "assignee": "BUILD-01",
                   "created_by": "LEAD-01"})
        thread.join(timeout=10)
        self.assertEqual(result["code"], 200)
        self.assertLess(result["elapsed"], 5)
        self.assertTrue(any(e["type"] == "task_created"
                            for e in result["body"]["events"]))


class UpdateTemplateTest(unittest.TestCase):
    """Update không ghi đè vùng người dùng, kể cả manifest bị chèn vùng cấm."""

    def _copy_template(self, dst):
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(
            ".git", "data", "local", ".env", ".template-backup", "__pycache__"))

    def test_update_preserves_user_zone_and_rejects_hand_edit(self):
        with tempfile.TemporaryDirectory() as tmp:
            user, source = Path(tmp) / "user", Path(tmp) / "source"
            self._copy_template(user)
            self._copy_template(source)
            # Người dùng có quy tắc riêng trong local/_ai và .env thật.
            (user / "local" / "rules").mkdir(parents=True)
            (user / "local" / "rules" / "user-rules.md").write_text(
                "quy tắc riêng KHÔNG ĐƯỢC ĐÈ\n", encoding="utf-8")
            (user / "_ai" / "rules").mkdir(parents=True)
            (user / "_ai" / "rules" / "user-rules.md").write_text(
                "project rules KHÔNG ĐƯỢC ĐÈ\n", encoding="utf-8")
            (user / ".env").write_text("OFFICE_HOST=gia-tri-that\n", encoding="utf-8")
            before = {p: hashlib.sha256((user / p).read_bytes()).hexdigest()
                      for p in ("local/rules/user-rules.md",
                                "_ai/rules/user-rules.md", ".env")}
            # Bản template mới: sửa core + manifest bị chèn vùng cấm.
            (source / "core" / "rules" / "10-workflow.md").write_text(
                "# Quy trình bản mới\n", encoding="utf-8")
            manifest = json.loads((source / "template-manifest.json").read_text())
            manifest["template_owned"] += ["local", ".env", "_ai"]
            (source / "template-manifest.json").write_text(json.dumps(manifest))
            run = subprocess.run(
                ["bash", "scripts/update-template.sh", "--source", str(source)],
                cwd=user, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("BỎ QUA (vùng cấm)", run.stdout)
            after = {p: hashlib.sha256((user / p).read_bytes()).hexdigest()
                     for p in before}
            self.assertEqual(before, after)
            self.assertEqual(
                (user / "core" / "rules" / "10-workflow.md").read_text(
                    encoding="utf-8"), "# Quy trình bản mới\n")
            # Sửa tay file vùng template -> update lần sau phải dừng, không đè.
            (user / "core" / "rules" / "00-mandatory.md").write_text(
                "sửa tay\n", encoding="utf-8")
            run = subprocess.run(
                ["bash", "scripts/update-template.sh", "--source", str(source)],
                cwd=user, capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("bị sửa tay", run.stdout + run.stderr)


class NoSecretsTest(unittest.TestCase):
    def test_check_no_secrets_clean(self):
        run = subprocess.run(["bash", "scripts/check-no-secrets.sh"], cwd=ROOT,
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)


class SchemaMigrationTest(unittest.TestCase):
    def test_existing_tasks_keep_data_and_gain_workflow_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "data"
            data_dir.mkdir()
            db = sqlite3.connect(data_dir / "office.sqlite3")
            db.execute("""
                CREATE TABLE tasks(
                  id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
                  detail TEXT NOT NULL DEFAULT '', assignee TEXT NOT NULL DEFAULT '',
                  created_by TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'open',
                  result TEXT NOT NULL DEFAULT '', job TEXT NOT NULL DEFAULT '',
                  created_at TEXT NOT NULL, updated_at TEXT NOT NULL)
            """)
            db.execute(
                "INSERT INTO tasks(title,created_at,updated_at) VALUES(?,?,?)",
                ("task cũ", "2026-01-01T00:00:00+00:00",
                 "2026-01-01T00:00:00+00:00"))
            db.commit()
            db.close()
            office = office_server.Office(data_dir, ["LEAD-01"])
            try:
                task = office.db.execute("SELECT * FROM tasks WHERE id=1").fetchone()
                self.assertEqual(task["title"], "task cũ")
                self.assertEqual(
                    {"after_task_id", "pinned", "reviewer", "review_decision",
                     "review_result"} -
                    {row[1] for row in office.db.execute("PRAGMA table_info(tasks)")},
                    set())
            finally:
                office.db.close()


if __name__ == "__main__":
    unittest.main()
