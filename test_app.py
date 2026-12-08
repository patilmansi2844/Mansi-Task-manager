"""Acceptance checks against a real server process, including a restart."""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

PORT = "5055"
BASE = "http://127.0.0.1:" + PORT
HERE = os.path.dirname(os.path.abspath(__file__))


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res:
            raw = res.read()
            return res.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def start(db):
    env = dict(os.environ, TASKS_DB=db, PORT=PORT)
    proc = subprocess.Popen([sys.executable, os.path.join(HERE, "app.py")], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            call("GET", "/tasks")
            return proc
        except OSError:
            time.sleep(0.1)
    proc.kill()
    raise RuntimeError("Server did not start")


def stop(proc):
    proc.terminate()
    proc.wait()


def check(name, condition):
    print(("PASS " if condition else "FAIL ") + name)
    if not condition:
        raise SystemExit(1)


with tempfile.TemporaryDirectory() as tmp:
    db = os.path.join(tmp, "test.db")
    server = start(db)
    try:
        s1, first = call("POST", "/tasks", {"title": "Read chapter"})
        s2, second = call("POST", "/tasks", {"title": "Send email"})
        check("two tasks created as incomplete",
              s1 == s2 == 201 and not first["completed"] and not second["completed"])
        status, task = call("PATCH", f"/tasks/{first['id']}", {"completed": True})
        check("first task marked complete", status == 200 and task["completed"] is True)
        check("second task deleted", call("DELETE", f"/tasks/{second['id']}")[0] == 204)
        check("blank title returns 400", call("POST", "/tasks", {"title": ""})[0] == 400)
        check("whitespace title returns 400", call("POST", "/tasks", {"title": "   "})[0] == 400)
        check("PATCH unknown id returns 404", call("PATCH", "/tasks/999", {"completed": True})[0] == 404)
        check("DELETE unknown id returns 404", call("DELETE", "/tasks/999")[0] == 404)
        check("non-boolean completed returns 400",
              call("PATCH", f"/tasks/{first['id']}", {"completed": "yes"})[0] == 400)
        stop(server)
        server = start(db)
        _, tasks = call("GET", "/tasks")
        check("data survives restart",
              tasks == [{"id": first["id"], "title": "Read chapter", "completed": True}])
    finally:
        stop(server)

print("All checks passed")
