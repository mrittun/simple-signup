# Signup App (Flask + MySQL backend, React frontend)

A simple signup/login example app with a protected "Welcome" page.

* **Backend:** Python Flask, SQLAlchemy, PyMySQL, JWT (PyJWT), Flask-Migrate
* **Database:** MySQL
* **Frontend:** React (Create React App), React Router, Axios

This README explains — step by step — how to set up both backend and frontend, run migrations, start the apps, and troubleshoot common issues.

---

## Table of contents

1. [Prerequisites](#prerequisites)
2. [Project layout](#project-layout)
3. [Backend setup (Flask + MySQL)](#backend-setup-flask--mysql)

   * [Create virtualenv & install deps](#create-virtualenv--install-deps)
   * [.env example](#env-example)
   * [Database: create schema & user](#database-create-schema--user)
   * [Initialize migrations & create tables](#initialize-migrations--create-tables)
   * [Run backend](#run-backend)
4. [Frontend setup (React)](#frontend-setup-react)

   * [Install & run](#install--run)
   * [How the frontend uses the API](#how-the-frontend-uses-the-api)
5. [API endpoints](#api-endpoints)
6. [Auth flow details](#auth-flow-details)
7. [Troubleshooting & common fixes](#troubleshooting--common-fixes)
8. [Generate secure secrets](#generate-secure-secrets)
9. [Optional: Docker-compose suggestion](#optional-docker-compose-suggestion)

---

## Prerequisites

* Python 3.8+ (3.10 recommended)
* Node.js 16+ and npm
* MySQL server (local or remote) or Docker
* `git` (optional)

---

## Project layout

```
project-root/
  backend/
    app.py
    config.py
    models.py
    requirements.txt
    .env
    venv/
  frontend/
    package.json
    src/
      pages/Signup.jsx
      pages/Login.jsx
      pages/Welcome.jsx
      utils/auth.js
  README.md
```

---

## Backend setup (Flask + MySQL)

### 1) Create virtualenv & install deps

```bash
cd backend
python -m venv venv
# Windows (PowerShell)
venv\Scripts\activate
# Mac / Linux
# source venv/bin/activate

pip install -r requirements.txt
# If you don't have a requirements.txt, install:
# pip install flask flask-cors flask-sqlalchemy flask-migrate python-dotenv PyJWT werkzeug pymysql
```

> **Note:** Make sure you run `pip` while the virtualenv is active. The CLI prompt should show `(venv)`.

### 2) .env example

Create a `.env` file in `backend/` with these variables (DO NOT commit to git):

```
FLASK_ENV=development
SECRET_KEY=replace_with_long_random_value
JWT_SECRET=replace_with_long_random_value
JWT_EXP_SECONDS=3600
DATABASE_URL=mysql+pymysql://db_user:db_pass@127.0.0.1/signup_demo
```

* Use `pymysql` driver in the connection string when using SQLAlchemy: `mysql+pymysql://...`.

### 3) Database: create schema & user

Open MySQL client and run (example):

```sql
CREATE DATABASE signup_demo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'demo_user'@'localhost' IDENTIFIED BY 'demo_pass';
GRANT ALL PRIVILEGES ON signup_demo.* TO 'demo_user'@'localhost';
FLUSH PRIVILEGES;
```

Adjust names/passwords for your environment and update `DATABASE_URL` in `.env` accordingly.

### 4) Initialize migrations & create tables

Set the Flask app environment variable and run migrations:

**Windows (PowerShell)**

```powershell
setx FLASK_APP "app.py"
# Close this terminal and reopen (setx requires a new session), or use:
$env:FLASK_APP = "app.py"  # temporary for the session

flask db init
flask db migrate -m "init"
flask db upgrade
```

**Mac / Linux**

```bash
export FLASK_APP=app.py
flask db init
flask db migrate -m "init"
flask db upgrade
```

If `flask db` is not found, ensure `flask-migrate` is installed and `Migrate(app, db)` is called inside your `create_app()`.

### 5) Run backend

```bash
python app.py
# or
flask run
```

Server default: `http://127.0.0.1:5000`

---

## Frontend setup (React)

### 1) Install & run

```bash
cd frontend
npm install
npm start
```

Default: `http://localhost:3000`

### 2) How the frontend uses the API

* On successful login, backend returns a JSON with `access_token`.
* The frontend stores this token (e.g., `localStorage.setItem('token', token)` via `utils/auth.js`).
* For protected requests (Welcome page) the frontend includes the header:

```
Authorization: Bearer <token>
```

Example Axios call in `Welcome.jsx`:

```js
const token = getToken();
const res = await axios.get("http://localhost:5000/api/welcome", {
  headers: { Authorization: `Bearer ${token}` }
});
```

---

## API endpoints

* `POST /api/signup` — body: `{ email, password, name? }` → creates user
* `POST /api/login` — body: `{ email, password }` → returns `{ access_token, user }
* `GET /api/welcome` — protected (Bearer token) → returns welcome message and user info

Adjust routes or route prefixes if your code differs.

---

## Auth flow details

* Backend creates a JWT with payload:

```py
payload = {
  "sub": str(user.id),          # always store as string
  "exp": datetime.utcnow() + timedelta(seconds=int(os.getenv("JWT_EXP_SECONDS", 3600)))
}
```

* When decoding, convert `sub` back to int:

```py
data = jwt.decode(token, app.config["JWT_SECRET"], algorithms=["HS256"])
user = User.query.get(int(data["sub"]))
```

* Keep `JWT_SECRET` consistent (load from `.env` with `python-dotenv`).

---

## Troubleshooting & common fixes

### `ImportError: cannot import name 'Config' from 'config'`

* Ensure `config.py` defines `class Config:`.

### `ModuleNotFoundError: No module named 'pymysql'`

* Run: `pip install pymysql` inside your virtualenv.

### `Error: No such command 'db'` or `flask db` missing:

* Install `flask-migrate` and ensure `Migrate(app, db)` is called.

### `401 Missing Authorization header` or `GET /api/welcome 401`:

* Check frontend includes header: `Authorization: Bearer <token>`.
* Inspect browser DevTools → Network → Request Headers.

### `Token error: Subject must be a string`

* Convert `sub` to string when encoding the token and cast to `int` when reading.

### `JWT decode errors / invalid token`:

* Ensure the same `JWT_SECRET` is used during encode and decode.
* Ensure token not truncated; the full token should be stored and forwarded.

### CORS issues

* Use `flask_cors.CORS(app, resources={r"/api/*": {"origins": "http://localhost:3000"}})`
* If preflight OPTIONS is failing, allow necessary headers and methods.

---

## Generate secure secrets (recommended)

Use Python to generate strong secrets:

```bash
python - <<EOF
import secrets
print(secrets.token_hex(32))
EOF
```

Place outputs into `.env` for `SECRET_KEY` and `JWT_SECRET`.

---

## Optional: Docker Compose suggestion

You can containerize MySQL + Flask + React with `docker-compose`. Example high-level services:

* `db` — mysql:8
* `backend` — build from `backend/Dockerfile`, environment variables injected
* `frontend` — build from `frontend/Dockerfile` (or use `vite` dev)

If you want a full `docker-compose.yml` and Dockerfiles, I can add them in a follow-up.

---

## Quick test with `curl`

1. Signup:

```bash
curl -X POST http://localhost:5000/api/signup -H "Content-Type: application/json" -d '{"email":"test@test.com","password":"pass123","name":"Test"}'
```

2. Login (save token):

```bash
curl -X POST http://localhost:5000/api/login -H "Content-Type: application/json" -d '{"email":"test@test.com","password":"pass123"}'
```

Copy `access_token` from the response.

3. Welcome (use token):

```bash
curl -H "Authorization: Bearer <your_token_here>" http://localhost:5000/api/welcome
```

---

## Closing notes

* This README is designed for local development and learning — do not use these exact defaults in production.
* In production:

  * Use HTTPS
  * Use httpOnly, secure cookies for auth tokens or short-lived access tokens + refresh tokens
  * Put Flask behind a WSGI server (Gunicorn/Uvicorn) and a reverse proxy (nginx)
  * Store secrets in a secret manager (AWS Secrets Manager, GCP Secret Manager, Vault)

---

![Sign Up Page](signup.jpg)
