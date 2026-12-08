# Mansi's Task Manager (REST API + Simple UI)

A shared task list for one computer. Stack: Python, Flask, SQLite, plain HTML/JavaScript.

## Extra features
- Edit a task title with the **Edit** button.
- Filter the list: All, Unfinished or Completed.

## Install and run
Requires Python 3.9+.

Windows (PowerShell):

    python -m venv venv
    .\venv\Scripts\python -m pip install -r requirements.txt
    .\venv\Scripts\python app.py

Linux / macOS:

    python3 -m venv venv
    ./venv/bin/python -m pip install -r requirements.txt
    ./venv/bin/python app.py

Open http://127.0.0.1:5000. Data is stored in `tasks.db`, created on first run.

## API
| Method | Path | Body | Success | Errors |
|---|---|---|---|---|
| GET | /tasks | none | 200 | |
| POST | /tasks | {"title": "..."} | 201 | 400 blank title |
| PATCH | /tasks/:id | {"completed": true} and/or {"title": "..."} | 200 | 400, 404 |
| DELETE | /tasks/:id | none | 204 | 404 |

## Test data
`Read chapter`, `Send email`, an empty title and a whitespace-only title.

## Automated checks
Uses a temporary database and port 5055.

    .\venv\Scripts\python test_app.py      (Windows)
    ./venv/bin/python test_app.py          (Linux / macOS)

## Acceptance evidence
Screenshots were taken before a later update to the page (styling, Edit button and filters).

| Check | Actual result | Screenshot |
|---|---|---|
| Add two tasks | Both appeared as incomplete | [View](Screenshots/1-added.png) |
| Complete first and refresh | Stayed complete | [View](Screenshots/2-completed.png) |
| Delete second | Task was removed | [View](Screenshots/3-deleted.png) |
| Submit blank title | Error shown, no task created | [View](Screenshots/4-blank.png) |
| Restart backend | Completed task survived (screenshot from an earlier run with task "read chap") | [View](Screenshots/5-Resarted.png) |

### Automated test output
```
PASS two tasks created as incomplete
PASS first task marked complete
PASS second task deleted
PASS blank title returns 400
PASS whitespace title returns 400
PASS PATCH unknown id returns 404
PASS DELETE unknown id returns 404
PASS non-boolean completed returns 400
PASS data survives restart
All checks passed
```

## Known limitations
- No login; the server listens on 127.0.0.1 only.
- Runs on Flask's development server; not intended for deployment.
- The list does not auto-refresh across open tabs.
- The selected filter resets to All when the page is refreshed.
