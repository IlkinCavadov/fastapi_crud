# 🗂️ Task Manager API

A production-ready REST API built with **FastAPI** and **PostgreSQL**, featuring JWT authentication, role-based access control, Argon2id password hashing, and full Docker support.

---

## 🚀 Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy (async) |
| Validation | Pydantic v2 |
| Password Hashing | Argon2id |
| Authentication | JWT (PyJWT) |
| Containerization | Docker + Docker Compose |
| Python | 3.12 |

---

## 🏗️ Project Structure

```
app/
├── core/
│   ├── config.py              ← settings from .env
│   └── auth/
│       ├── hashing.py         ← Argon2id password hashing
│       ├── tokens.py          ← JWT create + decode
│       ├── dependencies.py    ← get_current_user dependency
│       ├── permissions.py     ← role checking
│       └── rate_limiter.py    ← brute force protection
├── db/
│   ├── base.py                ← SQLAlchemy declarative base
│   ├── session.py             ← async engine + get_db()
│   └── init_db.py             ← create tables on startup
├── models/
│   ├── user.py                ← User ORM model
│   └── item.py                ← Task ORM model
├── schemas/
│   ├── user.py                ← Pydantic schemas
│   └── item.py                ← Pydantic schemas
├── routers/
│   ├── auth.py                ← register, login
│   ├── users.py               ← user management
│   └── items.py               ← task CRUD
└── main.py                    ← app entry point
```

---

## 🐳 Docker Setup (Recommended)

### Requirements
- Docker
- Docker Compose
- Colima (Mac only) — `brew install colima`

### 1. Clone the repository
```bash
git clone https://github.com/IlkinCavadov/fastapi_crud.git
cd fastapi_crud
```

### 2. Create `.env` file
```bash
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@db:5432/taskmanager
POSTGRES_DB=taskmanager
POSTGRES_USER=postgres
POSTGRES_PASSWORD=yourpassword
JWT_SECRET=your_very_long_random_secret_minimum_32_characters
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=30
```

### 3. Start Colima (Mac only)
```bash
colima start --network-address
colima ls  # note the IP address
```

### 4. Start the app
```bash
docker-compose up --build
```

### 5. Access Swagger docs
```
http://localhost:8000/docs
# Mac with Colima: http://<colima-ip>:8000/docs
```

### Other useful commands
```bash
docker-compose down          # stop services
docker-compose down -v       # stop and remove volumes (wipes database)
docker-compose up --build    # rebuild after code changes
```

---

## ⚙️ Local Development (Without Docker)

### 1. Clone and setup
```bash
git clone https://github.com/IlkinCavadov/fastapi_crud.git
cd fastapi_crud
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Create `.env` file
```bash
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5432/taskmanager
JWT_SECRET=your_very_long_random_secret_minimum_32_characters
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=30
```

### 3. Create database
```bash
psql -U postgres
CREATE DATABASE taskmanager;
\q
```

### 4. Run the app
```bash
uvicorn app.main:app --reload
```

### 5. Open Swagger docs
```
http://localhost:8000/docs
```

---

## 🔐 Authentication

**1. Register:**
```bash
POST /api/v1/auth/register
```

**2. Login and get token:**
```bash
POST /api/v1/auth/login
```

**3. Use token in requests:**
```bash
Authorization: Bearer YOUR_TOKEN
```

**4. In Swagger — click the 🔒 Authorize button and paste your token.**

---

## 👥 Roles & Permissions

| Endpoint | user | manager | superuser |
|---|---|---|---|
| Create task | own only | any user | any user |
| Read tasks | own only | all tasks | all tasks |
| Update task | status only | all fields | all fields |
| Delete task | ❌ | ✅ | ✅ |
| View all users | ❌ | ❌ | ✅ |
| Change user role | ❌ | ❌ | ✅ |
| Deactivate user | ❌ | ❌ | ✅ |
| Delete user | ❌ | ❌ | ✅ |

---

## 📋 API Endpoints

### Auth
```
POST   /api/v1/auth/register     → create account
POST   /api/v1/auth/login        → get JWT token
```

### Tasks
```
POST   /api/v1/items/            → create task
GET    /api/v1/items/            → list tasks (paginated)
GET    /api/v1/items/{id}        → get single task
PATCH  /api/v1/items/{id}        → update task
DELETE /api/v1/items/{id}        → delete task
```

### Users
```
GET    /api/v1/users/me              → get my profile
GET    /api/v1/users/                → list all users (superuser)
PATCH  /api/v1/users/{id}/role       → change user role (superuser)
PATCH  /api/v1/users/{id}/deactivate → deactivate user (superuser)
DELETE /api/v1/users/{id}            → delete user (superuser)
```

---

## 🔒 Security Features

- **Argon2id** password hashing — winner of Password Hashing Competition
- **JWT tokens** with configurable expiry
- **Role-based access control** — three roles with strict permission matrix
- **Rate limiting** — account locked after 5 failed login attempts
- **Timing-attack resistance** — dummy hash check when user not found
- **No sensitive data in JWT** — only user id in token payload

---

## 🧪 Quick Test

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"firstname":"John","lastname":"Doe","username":"johndoe","email":"john@example.com","password":"SecurePass123!"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"SecurePass123!"}'

# Get profile (paste token from login)
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## 👤 Author

**Ilkin Javadov**
- GitHub: [@IlkinCavadov](https://github.com/IlkinCavadov)

---

## 📄 License

MIT License
