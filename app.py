"""
TaskFlow - Project Management System (Lab 7)

Security features demonstrated:
  * HTTP Basic Authentication with a custom @requires_auth decorator
  * Credentials read from environment variables (never hard-coded)
  * Constant-time comparison using hmac.compare_digest()
"""
import hmac
import os
from functools import wraps

from flask import Flask, Response, render_template, request

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Demo data (no database needed)
# ---------------------------------------------------------------------------
PROJECTS = [
    {"name": "Website Redesign",
     "description": "Refresh the company website with a modern, responsive design.",
     "status": "Active", "progress": 72, "deadline": "15 Dec 2026"},
    {"name": "Mobile App Launch",
     "description": "Plan and release the first version of the customer mobile app.",
     "status": "Planning", "progress": 35, "deadline": "28 Jan 2027"},
    {"name": "Cloud Migration",
     "description": "Move the university portal services to an AWS EC2 server.",
     "status": "Review", "progress": 90, "deadline": "05 Dec 2026"},
]

TASKS = [
    {"id": 1, "name": "Design homepage mockup", "project": "Website Redesign",
     "priority": "High", "status": "Done", "due": "02 Dec 2026"},
    {"id": 2, "name": "Build responsive navbar", "project": "Website Redesign",
     "priority": "Medium", "status": "In Progress", "due": "08 Dec 2026"},
    {"id": 3, "name": "Write user stories", "project": "Mobile App Launch",
     "priority": "High", "status": "In Progress", "due": "10 Dec 2026"},
    {"id": 4, "name": "Set up login screen", "project": "Mobile App Launch",
     "priority": "Medium", "status": "To Do", "due": "20 Dec 2026"},
    {"id": 5, "name": "Launch EC2 instance", "project": "Cloud Migration",
     "priority": "High", "status": "Done", "due": "28 Nov 2026"},
    {"id": 6, "name": "Configure security group", "project": "Cloud Migration",
     "priority": "High", "status": "Done", "due": "30 Nov 2026"},
    {"id": 7, "name": "Test application backups", "project": "Cloud Migration",
     "priority": "Low", "status": "To Do", "due": "04 Dec 2026"},
    {"id": 8, "name": "Publish privacy page", "project": "Website Redesign",
     "priority": "Low", "status": "To Do", "due": "12 Dec 2026"},
]

ACTIVITY = [
    {"text": "Launch EC2 instance was marked as Done", "time": "2 hours ago"},
    {"text": "Build responsive navbar moved to In Progress", "time": "5 hours ago"},
    {"text": "Write user stories was assigned High priority", "time": "Yesterday"},
    {"text": "Cloud Migration reached 90% progress", "time": "2 days ago"},
]


# ---------------------------------------------------------------------------
# HTTP Basic Authentication
# ---------------------------------------------------------------------------
def unauthorized():
    """Return HTTP 401 and ask the browser to show its login popup."""
    response = Response(render_template("401.html"), 401)
    response.headers["WWW-Authenticate"] = 'Basic realm="TaskFlow", charset="UTF-8"'
    return response


def requires_auth(view):
    """Decorator: allow access only with the correct Basic Auth credentials."""

    @wraps(view)
    def decorated(*args, **kwargs):
        # 1. Expected credentials come from environment variables.
        expected_user = os.environ.get("APP_USERNAME")
        expected_pass = os.environ.get("APP_PASSWORD")

        # 2. Fail securely: if the server is not configured, nobody gets in.
        if not expected_user or not expected_pass:
            return render_template("401.html", config_error=True), 500

        # 3. Credentials sent by the browser.
        auth = request.authorization
        if auth is None or auth.username is None:
            return unauthorized()

        # 4. Constant-time comparison (prevents timing attacks).
        #    Both checks always run, then the results are combined.
        user_ok = hmac.compare_digest(auth.username.encode("utf-8"),
                                      expected_user.encode("utf-8"))
        pass_ok = hmac.compare_digest((auth.password or "").encode("utf-8"),
                                      expected_pass.encode("utf-8"))
        if not (user_ok and pass_ok):
            return unauthorized()

        return view(*args, **kwargs)

    return decorated


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard")
@requires_auth
def dashboard():
    total = len(TASKS)
    done = sum(1 for t in TASKS if t["status"] == "Done")
    stats = {"projects": len(PROJECTS), "tasks": total,
             "completed": done, "pending": total - done}
    return render_template("dashboard.html", show_sidebar=True,
                           username=request.authorization.username,
                           stats=stats, projects=PROJECTS,
                           tasks=TASKS, activity=ACTIVITY)


@app.route("/projects")
@requires_auth
def projects():
    return render_template("projects.html", show_sidebar=True,
                           username=request.authorization.username,
                           projects=PROJECTS)


@app.route("/tasks")
@requires_auth
def tasks():
    return render_template("tasks.html", show_sidebar=True,
                           username=request.authorization.username,
                           tasks=TASKS)


@app.route("/security")
def security():
    return render_template("security.html", show_sidebar=True, username=None)


if __name__ == "__main__":
    # 0.0.0.0 lets you open the site from outside the EC2 VM (port 5000).
    app.run(host="0.0.0.0", port=5000, debug=False)
