# Task Manager (REST API + Simple UI)

A shared task list for one computer. Stack: Python, Flask, SQLite, plain HTML/JavaScript.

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
| Check | Actual result | Screenshot |
|---|---|---|
| Add two tasks, both incomplete | TODO | screenshots/1-added.png |
| First stays complete after refresh | TODO | screenshots/2-completed.png |
| Second task deleted | TODO | screenshots/3-deleted.png |
| Blank title rejected with visible error | TODO | screenshots/4-blank.png |
| Data survives backend restart | TODO | screenshots/5-restart.png |

## Known limitations
- No login; the server listens on 127.0.0.1 only.
- Runs on Flask's development server; not intended for deployment.
- The list does not auto-refresh across open tabs.
- The UI cannot edit titles (the API can).
