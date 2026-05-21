# Inventory Management REST API

A **production-ready full-stack inventory management application** built with FastAPI, PostgreSQL, React, Docker, GitHub Actions CI/CD, and AWS deployment readiness.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0 (async), Pydantic v2 |
| Database | PostgreSQL 16, Alembic migrations |
| Auth | JWT (access + refresh tokens), bcrypt, RBAC |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, TanStack Query |
| Testing | pytest, pytest-cov, pytest-asyncio, HTTPX |
| Container | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Deployment | AWS EC2, Nginx, Gunicorn/Uvicorn |

---

## Features

- **JWT Authentication** — access token (30 min) + refresh token (7 days) with rotation
- **Role-Based Access Control** — `admin` (full CRUD) and `viewer` (read-only)
- **Inventory CRUD** — create, read, update, delete inventory items
- **Search** — case-insensitive search across name and SKU
- **Filter** — by category, supplier, low stock
- **Sort** — by any field, ascending or descending
- **Pagination** — configurable page size (max 100)
- **Low Stock Alerts** — items flagged when quantity < 10
- **Modern Dashboard UI** — sidebar nav, stats cards, sortable table, toast notifications
- **Protected Routes** — client-side route guards for auth and admin roles
- **Swagger Docs** — auto-generated at `/docs`

---

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 16+ (or Docker)

### Option A — Docker Compose (Recommended)

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd inventory-management

# 2. Set the JWT secret (required)
echo "JWT_SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')" > backend/.env

# 3. Start all services
docker compose up --build

# Access points:
# Frontend:    http://localhost:3000
# Backend API: http://localhost:8000
# Swagger UI:  http://localhost:8000/docs
# Nginx proxy: http://localhost:80
```

### Option B — Local Development

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Copy and configure environment
cp .env.example .env
# Edit .env — set DATABASE_URL and JWT_SECRET_KEY at minimum

# Generate a JWT secret
python -c "import secrets; print(secrets.token_hex(32))"

# Run database migrations
alembic upgrade head

# Start development server (hot reload)
uvicorn app.main:app --reload --port 8000

# API available at: http://localhost:8000
# Swagger UI:       http://localhost:8000/docs
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Copy and configure environment
cp .env.example .env
# Edit .env — set VITE_API_BASE_URL=http://localhost:8000

# Start development server
npm run dev

# Available at: http://localhost:5173
```

---

## Environment Variables

### Backend (`backend/.env`)

```env
# Required
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/inventory_db
JWT_SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_hex(32))">

# Optional (have sensible defaults)
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
APP_ENV=development
DEBUG=true
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
LOG_LEVEL=INFO
BCRYPT_ROUNDS=12
RATE_LIMIT_PER_MINUTE=60
```

### Frontend (`frontend/.env`)

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=Inventory Manager
VITE_LOW_STOCK_THRESHOLD=10
```

---

## API Documentation

### Authentication Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/v1/auth/register` | No | Register new user |
| POST | `/api/v1/auth/login` | No | Login, receive tokens |
| POST | `/api/v1/auth/refresh` | No | Refresh access token |
| POST | `/api/v1/auth/logout` | Yes | Revoke refresh token |
| GET  | `/api/v1/auth/me` | Yes | Get current user |

### Inventory Endpoints

| Method | Endpoint | Auth | Role | Description |
|--------|----------|------|------|-------------|
| GET | `/api/v1/inventory` | Yes | Any | List items (paginated) |
| POST | `/api/v1/inventory` | Yes | Admin | Create item |
| GET | `/api/v1/inventory/{id}` | Yes | Any | Get item by ID |
| PUT | `/api/v1/inventory/{id}` | Yes | Admin | Update item |
| DELETE | `/api/v1/inventory/{id}` | Yes | Admin | Delete item |

### Query Parameters (GET /inventory)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `page` | int | 1 | Page number |
| `page_size` | int | 20 | Items per page (max 100) |
| `search` | string | — | Search name or SKU |
| `category` | string | — | Filter by category |
| `supplier` | string | — | Filter by supplier |
| `low_stock` | bool | — | Only show low stock |
| `sort_by` | string | created_at | Sort field |
| `sort_order` | string | desc | asc or desc |

---

## Running Tests

```bash
cd backend

# Run all tests
pytest

# With coverage report
pytest --cov=app --cov-report=term-missing --cov-report=html

# Minimum coverage gate (80%)
pytest --cov=app --cov-fail-under=80

# Run specific test file
pytest tests/test_inventory.py -v

# Run specific test class
pytest tests/test_auth.py::TestLogin -v
```

Coverage report is generated at `backend/htmlcov/index.html`.

---

## Database Migrations

```bash
cd backend

# Apply all pending migrations
alembic upgrade head

# Roll back one migration
alembic downgrade -1

# Create a new migration (auto-detect changes)
alembic revision --autogenerate -m "add new field"

# Show migration history
alembic history

# Show current migration
alembic current
```

---

## Code Quality

```bash
cd backend

# Format code
black .
isort .

# Lint
flake8 .
```

```bash
cd frontend

# Lint
npm run lint

# Type check
npm run type-check

# Format
npm run format
```

---

## Project Structure

```
inventory-management/
├── PROJECT_BLUEPRINT.md     # Complete architecture spec
├── README.md
├── docker-compose.yml       # Local development
├── docker-compose.prod.yml  # Production
├── .github/
│   └── workflows/
│       └── ci.yml           # GitHub Actions pipeline
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app factory
│   │   ├── api/             # HTTP layer (routes, deps)
│   │   ├── core/            # Config, security, logging, exceptions
│   │   ├── db/              # Engine, session, base model
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/        # Business logic
│   │   ├── repositories/    # Database queries
│   │   └── middleware/      # Request logging
│   ├── alembic/             # Database migrations
│   ├── tests/               # pytest test suite
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/             # Axios client + API functions
│   │   ├── components/      # Reusable UI components
│   │   ├── contexts/        # Auth context
│   │   ├── hooks/           # Custom React hooks
│   │   ├── pages/           # Page components
│   │   ├── routes/          # Route protection
│   │   └── types/           # TypeScript types
│   ├── package.json
│   ├── Dockerfile
│   └── .env.example
└── nginx/
    ├── nginx.conf           # Development reverse proxy
    └── nginx.prod.conf      # Production with SSL
```

---

## AWS Deployment

### 1. Launch EC2 Instance

- **AMI**: Ubuntu 22.04 LTS
- **Instance type**: t3.small or larger
- **Security group**: Allow ports 22 (SSH), 80 (HTTP), 443 (HTTPS)

### 2. Install Docker on EC2

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y docker.io docker-compose-plugin
sudo usermod -aG docker ubuntu
newgrp docker
```

### 3. Deploy Application

```bash
# Clone repo
git clone <your-repo-url>
cd inventory-management

# Create production .env files
cat > backend/.env << EOF
DATABASE_URL=postgresql+asyncpg://postgres:STRONG_PASSWORD@db:5432/inventory_db
JWT_SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
APP_ENV=production
DEBUG=false
CORS_ORIGINS=https://yourdomain.com
EOF

# Create root .env for docker-compose.prod.yml
cat > .env << EOF
POSTGRES_USER=postgres
POSTGRES_PASSWORD=STRONG_PASSWORD
POSTGRES_DB=inventory_db
JWT_SECRET_KEY=<same as above>
CORS_ORIGINS=https://yourdomain.com
FRONTEND_API_URL=https://yourdomain.com
EOF

# Start production stack
docker compose -f docker-compose.prod.yml up -d --build
```

### 4. Configure SSL with Certbot

```bash
sudo apt install -y certbot
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Update nginx/nginx.prod.conf with your domain
# Restart Nginx
docker compose -f docker-compose.prod.yml restart nginx
```

---

## CI/CD Pipeline

The GitHub Actions pipeline (`.github/workflows/ci.yml`) runs on every push:

1. **Backend Lint** — Black, isort, flake8 checks
2. **Backend Tests** — pytest with PostgreSQL service, coverage report
3. **Frontend Checks** — ESLint, TypeScript, production build
4. **Docker Build** — builds both images (on push to main)

### Required GitHub Secrets (for deploy job)

| Secret | Description |
|--------|-------------|
| `EC2_HOST` | EC2 public IP or domain |
| `EC2_USER` | SSH username (ubuntu) |
| `EC2_SSH_KEY` | Private SSH key |

---

## Security Notes

- **Never commit `.env` files** — they are gitignored
- Generate `JWT_SECRET_KEY` with `python -c "import secrets; print(secrets.token_hex(32))"`
- Use strong PostgreSQL passwords in production
- Enable HTTPS via Certbot before going live
- Rate limiting is enabled (60 req/min by default)
- All passwords are bcrypt-hashed with 12 rounds
- Refresh tokens are rotated on each use

---

## License

MIT
