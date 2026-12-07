# TaskFlow - Project Management System (Lab 7)

TaskFlow is a small, modern project management website built with **Python and Flask**.
It shows projects, tasks and a dashboard with demo data (no database needed).
The main goal of this Lab 7 project is **secure access using HTTP Basic Authentication**.

## Features

- Landing page with hero section, feature cards and footer
- Dashboard with totals, project progress, recent activity and a task table
- Projects page (3 sample projects with status, progress and deadline)
- Tasks page with search, status and priority filters, and live status changes (JavaScript)
- Security page explaining the concepts used
- Custom `@requires_auth` decorator protecting `/dashboard`, `/projects` and `/tasks`
- Credentials read from environment variables, compared with `hmac.compare_digest()`
- Responsive layout for phones and desktops
- Automated tests with pytest

## Technologies

Python 3, Flask, HTML, CSS, JavaScript, pytest, Git and GitHub.

## Project structure

```
TaskFlow-Lab7/
  app.py              Flask app, demo data and @requires_auth
  requirements.txt    Python packages
  .env.example        Template for environment variables (placeholders only)
  .gitignore          Files Git must not upload
  templates/          HTML pages (base, index, dashboard, projects, tasks, security, 401)
  static/css/         style.css
  static/js/          script.js
  tests/              test_auth.py
```

## Installation (Ubuntu / AWS EC2)

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git unzip
unzip TaskFlow-Lab7.zip
cd TaskFlow-Lab7
```

### Virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### Install packages

```bash
pip install -r requirements.txt
```

## Configure environment variables

The username and password are **never written in the code**. Set them in the terminal:

```bash
export APP_USERNAME="student"
export APP_PASSWORD="MyStrongPassword123"
```

Use your own strong password. These variables last only for the current terminal session.
If they are missing, the app refuses all access to protected pages (HTTP 500 with a clear message).

## Run the application

```bash
python app.py
```

Open `http://localhost:5000`. On AWS EC2, open `http://<EC2-PUBLIC-IP>:5000`
and allow **inbound TCP port 5000** in the instance's Security Group.

## Test authentication

With curl (the app must be running):

```bash
curl -i http://localhost:5000/dashboard                              # 401 + WWW-Authenticate
curl -i -u student:wrongpassword http://localhost:5000/dashboard     # 401
curl -i -u "$APP_USERNAME:$APP_PASSWORD" http://localhost:5000/dashboard   # 200
```

Automated tests:

```bash
pytest -v
```

In a browser, opening `/dashboard` shows the sign-in popup.

## Git initialization

```bash
git init
git add .
git status          # check that venv/ and .env are NOT listed
git commit -m "Initial commit: TaskFlow Lab 7"
git branch -M main
```

## Upload to GitHub

1. Create an empty repository named `TaskFlow-Lab7` on github.com (no README).
2. Run:

```bash
git remote add origin https://github.com/<your-username>/TaskFlow-Lab7.git
git push -u origin main
```

GitHub asks for a Personal Access Token instead of a password when you push over HTTPS.

## Security notes

- Basic Auth only Base64-encodes credentials, so use HTTPS in real deployments.
- `.env` is listed in `.gitignore` and must never be committed.
- `hmac.compare_digest()` compares in constant time to prevent timing attacks.
# Cloud-computing
