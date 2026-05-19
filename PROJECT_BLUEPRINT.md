# Inventory Management REST API — Project Blueprint

> **Version:** 1.0.0  
> **Status:** Production-Ready Design  
> **Last Updated:** 2025  
> **Purpose:** Complete specification for building and continuing this project. Another AI or developer can resume work from any phase using this document alone.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Functional Requirements](#2-functional-requirements)
3. [Non-Functional Requirements](#3-non-functional-requirements)
4. [Tech Stack & Reasoning](#4-tech-stack--reasoning)
5. [Backend Architecture](#5-backend-architecture)
6. [Frontend Architecture](#6-frontend-architecture)
7. [Database Schema & ER Diagram](#7-database-schema--er-diagram)
8. [API Contract Documentation](#8-api-contract-documentation)
9. [Authentication & Authorization Flow](#9-authentication--authorization-flow)
10. [Environment Variables](#10-environment-variables)
11. [Docker Architecture](#11-docker-architecture)
12. [CI/CD Architecture](#12-cicd-architecture)
13. [AWS Deployment](#13-aws-deployment)
14. [Testing Strategy](#14-testing-strategy)
15. [Security Considerations](#15-security-considerations)
16. [Error Handling Strategy](#16-error-handling-strategy)
17. [Logging Strategy](#17-logging-strategy)
18. [Pagination, Filtering, Sorting](#18-pagination-filtering-sorting)
19. [Validation Strategy](#19-validation-strategy)
20. [Rate Limiting Strategy](#20-rate-limiting-strategy)
21. [API Versioning Strategy](#21-api-versioning-strategy)
22. [Frontend State Management](#22-frontend-state-management)
23. [Frontend Route Protection](#23-frontend-route-protection)
24. [Theme System](#24-theme-system)
25. [Complete Folder Structure](#25-complete-folder-structure)
26. [Implementation Phases](#26-implementation-phases)
27. [Local Run Commands](#27-local-run-commands)
28. [Dependencies](#28-dependencies)
29. [Future Improvements](#29-future-improvements)

---

## 1. Project Overview

### Goal
Build a **scalable, production-ready full-stack Inventory Management application** that allows businesses to track stock, manage suppliers, and control access via role-based permissions.

### Key Features
- JWT-based authentication (access + refresh tokens)
- Role-Based Access Control (admin / viewer)
- Full CRUD for inventory items
- Advanced search, filter, sort, and pagination
- Modern React dashboard UI
- Docker-compose for local development
- GitHub Actions CI/CD pipeline
- AWS EC2 deployment readiness

### Project Name
**Inventory Management REST API**

---

## 2. Functional Requirements

### 2.1 User Authentication
| Feature | Description |
|---------|-------------|
| Register | Create new user with hashed password |
| Login | Return access + refresh tokens |
| Logout | Invalidate refresh token |
| Refresh Token | Exchange valid refresh token for new access token |
| Password Hashing | bcrypt via passlib |

### 2.2 Role-Based Access Control
| Role | Permissions |
|------|-------------|
| `admin` | Create, Read, Update, Delete inventory items |
| `viewer` | Read-only access to inventory items |

### 2.3 Inventory Item Fields
| Field | Type | Notes |
|-------|------|-------|
| `id` | UUID | Primary key |
| `name` | String | Required |
| `sku` | String | Unique, required |
| `description` | Text | Optional |
| `quantity` | Integer | >= 0 |
| `price` | Decimal | >= 0 |
| `category` | String | Required |
| `supplier` | String | Optional |
| `created_at` | DateTime | Auto |
| `updated_at` | DateTime | Auto-update |

### 2.4 CRUD Operations
- `POST /api/v1/inventory` — Create item (admin only)
- `GET /api/v1/inventory` — List all items (paginated, filterable)
- `GET /api/v1/inventory/{id}` — Get item by ID
- `PUT /api/v1/inventory/{id}` — Update item (admin only)
- `DELETE /api/v1/inventory/{id}` — Delete item (admin only)

### 2.5 Additional Features
- Pagination via `page` / `page_size` query params
- Filtering by `category`, `supplier`, `low_stock`
- Search by `name` or `sku` via `search` query param
- Sorting via `sort_by` and `sort_order` query params
- Low stock alert filter (quantity below threshold)

### 2.6 Health Check
- `GET /health` — Returns service status and database connectivity

---

## 3. Non-Functional Requirements

| Requirement | Detail |
|-------------|--------|
| Clean Architecture | Layered: Router → Service → Repository → DB |
| Async Endpoints | FastAPI async where I/O bound |
| Exception Handling | Global handlers, custom exceptions |
| Centralized Logging | Structured JSON logging |
| Type Hints | 100% coverage in Python |
| API Documentation | Swagger + ReDoc auto-generated |
| Modularity | Feature-based modules, no monolithic files |
| Reusability | Shared utilities, base classes, mixins |
| Scalability | Stateless backend, horizontal scaling ready |
| Test Coverage | 85%+ via pytest-cov |

---

## 4. Tech Stack & Reasoning

### Backend
| Technology | Version | Why |
|------------|---------|-----|
| Python | 3.12+ | Modern async support, type hints |
| FastAPI | 0.111+ | High performance, async, auto-docs |
| SQLAlchemy | 2.0+ | Async ORM, type-safe queries |
| Pydantic | v2 | Fast validation, settings management |
| Alembic | 1.13+ | Declarative database migrations |
| PostgreSQL | 16+ | ACID compliant, production grade |
| passlib[bcrypt] | 1.7+ | Secure password hashing |
| python-jose | 3.3+ | JWT implementation |
| uvicorn | 0.30+ | ASGI server |
| gunicorn | 22+ | Process manager for production |

### Frontend
| Technology | Version | Why |
|------------|---------|-----|
| React | 18+ | Component model, ecosystem |
| TypeScript | 5+ | Type safety, better DX |
| Vite | 5+ | Fast builds, HMR |
| Tailwind CSS | 3+ | Utility-first, consistent design |
| React Query | 5+ | Server state management, caching |
| React Router | 6+ | Client routing |
| Axios | 1.7+ | HTTP client, interceptors |
| React Hook Form | 7+ | Performant forms |
| Zod | 3+ | Schema validation |
| Lucide React | Latest | Icon library |
| React Hot Toast | Latest | Toast notifications |

### Infrastructure
| Technology | Why |
|------------|-----|
| Docker | Consistent environments |
| Docker Compose | Multi-service local dev |
| GitHub Actions | Managed CI/CD |
| Nginx | Reverse proxy, SSL termination |
| AWS EC2 | Simple VM deployment |

---

## 5. Backend Architecture

### Layer Diagram
```
HTTP Request
    │
    ▼
┌─────────────────────────────────────────────┐
│              FastAPI Router                  │
│  (api/v1/endpoints/inventory.py)             │
│  - HTTP method binding                       │
│  - Path/query param extraction               │
│  - Dependency injection                      │
└─────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────┐
│            Service Layer                     │
│  (services/inventory_service.py)             │
│  - Business logic                            │
│  - Validation                                │
│  - Orchestration                             │
└─────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────┐
│           Repository Layer                   │
│  (repositories/inventory_repo.py)            │
│  - Database queries                          │
│  - SQLAlchemy ORM                            │
│  - Pagination logic                          │
└─────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────┐
│              PostgreSQL                       │
└─────────────────────────────────────────────┘
```

### Folder Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app factory
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py                # Dependency injection (DB session, current user)
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── router.py          # Aggregates all v1 routers
│   │       └── endpoints/
│   │           ├── __init__.py
│   │           ├── auth.py        # /auth/* endpoints
│   │           ├── inventory.py   # /inventory/* endpoints
│   │           └── health.py      # /health endpoint
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Pydantic Settings
│   │   ├── security.py            # JWT, password hashing
│   │   ├── exceptions.py          # Custom exception classes
│   │   └── logging.py             # Logger configuration
│   ├── db/
│   │   ├── __init__.py
│   │   ├── base.py                # SQLAlchemy declarative base
│   │   └── session.py             # Engine, session factory
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py                # User ORM model
│   │   └── inventory.py           # InventoryItem ORM model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py                # Login/register Pydantic schemas
│   │   ├── inventory.py           # Inventory Pydantic schemas
│   │   ├── common.py              # Shared schemas (pagination, etc.)
│   │   └── user.py                # User Pydantic schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py        # Auth business logic
│   │   └── inventory_service.py   # Inventory business logic
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base_repo.py           # Generic CRUD base
│   │   ├── user_repo.py           # User queries
│   │   └── inventory_repo.py      # Inventory queries
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── logging_middleware.py  # Request/response logging
│   └── utils/
│       ├── __init__.py
│       └── pagination.py          # Pagination helpers
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 001_initial_schema.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py                # Fixtures
│   ├── test_auth.py
│   ├── test_inventory.py
│   └── test_health.py
├── alembic.ini
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── .env.example
└── pyproject.toml                 # Black, isort, flake8 config
```

---

## 6. Frontend Architecture

### Folder Structure
```
frontend/
├── public/
│   └── favicon.ico
├── src/
│   ├── main.tsx                   # Entry point
│   ├── App.tsx                    # Root component, routing
│   ├── vite-env.d.ts
│   ├── api/
│   │   ├── client.ts              # Axios instance, interceptors
│   │   ├── auth.ts                # Auth API calls
│   │   └── inventory.ts           # Inventory API calls
│   ├── components/
│   │   ├── ui/                    # Generic UI components
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Modal.tsx
│   │   │   ├── Table.tsx
│   │   │   ├── Badge.tsx
│   │   │   ├── Card.tsx
│   │   │   ├── Spinner.tsx
│   │   │   ├── SkeletonLoader.tsx
│   │   │   └── ConfirmDialog.tsx
│   │   ├── layout/
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Navbar.tsx
│   │   │   ├── DashboardLayout.tsx
│   │   │   └── AuthLayout.tsx
│   │   └── inventory/
│   │       ├── InventoryTable.tsx
│   │       ├── InventoryForm.tsx
│   │       ├── InventoryFilters.tsx
│   │       └── StatsCard.tsx
│   ├── contexts/
│   │   └── AuthContext.tsx        # Auth state, token management
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── useInventory.ts
│   │   └── useDebounce.ts
│   ├── pages/
│   │   ├── LoginPage.tsx
│   │   ├── RegisterPage.tsx
│   │   ├── DashboardPage.tsx
│   │   ├── InventoryListPage.tsx
│   │   ├── InventoryDetailPage.tsx
│   │   ├── AddItemPage.tsx
│   │   ├── EditItemPage.tsx
│   │   ├── ProfilePage.tsx
│   │   └── UnauthorizedPage.tsx
│   ├── routes/
│   │   ├── ProtectedRoute.tsx     # Auth guard
│   │   ├── AdminRoute.tsx         # Admin role guard
│   │   └── index.tsx              # Route definitions
│   ├── store/
│   │   └── authStore.ts           # Zustand auth store
│   ├── types/
│   │   ├── auth.ts
│   │   └── inventory.ts
│   └── utils/
│       ├── formatters.ts
│       └── validators.ts
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
├── tailwind.config.js
├── .env.example
├── .eslintrc.json
├── .prettierrc
└── Dockerfile
```

### Component Hierarchy
```
App
├── AuthProvider
│   ├── Router
│   │   ├── /login → LoginPage
│   │   │   └── AuthLayout → LoginForm
│   │   ├── /register → RegisterPage
│   │   │   └── AuthLayout → RegisterForm
│   │   └── ProtectedRoute
│   │       └── DashboardLayout
│   │           ├── Sidebar
│   │           ├── Navbar
│   │           └── Outlet
│   │               ├── /dashboard → DashboardPage
│   │               │   └── StatsCards + RecentActivity
│   │               ├── /inventory → InventoryListPage
│   │               │   ├── InventoryFilters
│   │               │   ├── InventoryTable
│   │               │   └── Pagination
│   │               ├── /inventory/add → AddItemPage (AdminRoute)
│   │               │   └── InventoryForm
│   │               ├── /inventory/:id → InventoryDetailPage
│   │               ├── /inventory/:id/edit → EditItemPage (AdminRoute)
│   │               └── /profile → ProfilePage
└── Toaster (global)
```

---

## 7. Database Schema & ER Diagram

### Users Table
```sql
CREATE TABLE users (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email       VARCHAR(255) UNIQUE NOT NULL,
    username    VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role        VARCHAR(20) NOT NULL DEFAULT 'viewer',  -- 'admin' | 'viewer'
    is_active   BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
```

### Inventory Items Table
```sql
CREATE TABLE inventory_items (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name        VARCHAR(255) NOT NULL,
    sku         VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    quantity    INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    price       NUMERIC(10, 2) NOT NULL DEFAULT 0.00 CHECK (price >= 0),
    category    VARCHAR(100) NOT NULL,
    supplier    VARCHAR(255),
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_inventory_sku ON inventory_items(sku);
CREATE INDEX idx_inventory_category ON inventory_items(category);
CREATE INDEX idx_inventory_name ON inventory_items(name);
```

### Refresh Tokens Table
```sql
CREATE TABLE refresh_tokens (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token       TEXT UNIQUE NOT NULL,
    expires_at  TIMESTAMP WITH TIME ZONE NOT NULL,
    is_revoked  BOOLEAN NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_token ON refresh_tokens(token);
```

### ER Diagram (Text)
```
┌─────────────────┐          ┌──────────────────────┐
│     users       │          │   inventory_items     │
├─────────────────┤          ├──────────────────────┤
│ id (PK)         │          │ id (PK)               │
│ email           │          │ name                  │
│ username        │          │ sku (UNIQUE)           │
│ hashed_password │          │ description           │
│ role            │          │ quantity              │
│ is_active       │          │ price                 │
│ created_at      │          │ category              │
│ updated_at      │          │ supplier              │
└────────┬────────┘          │ created_at            │
         │                   │ updated_at            │
         │ 1                 └──────────────────────┘
         │
         │ N
┌────────▼────────────┐
│   refresh_tokens    │
├─────────────────────┤
│ id (PK)             │
│ user_id (FK→users)  │
│ token               │
│ expires_at          │
│ is_revoked          │
│ created_at          │
└─────────────────────┘
```

---

## 8. API Contract Documentation

### Base URL
- Local: `http://localhost:8000/api/v1`
- Production: `https://your-domain.com/api/v1`

### Authentication Endpoints

#### POST /auth/register
```json
// Request
{
  "email": "admin@example.com",
  "username": "adminuser",
  "password": "SecurePass123!",
  "role": "admin"
}

// Response 201
{
  "id": "uuid",
  "email": "admin@example.com",
  "username": "adminuser",
  "role": "admin",
  "is_active": true,
  "created_at": "2025-01-01T00:00:00Z"
}

// Error 400
{
  "detail": "Email already registered"
}
```

#### POST /auth/login
```json
// Request (form data: OAuth2 compatible)
username=adminuser&password=SecurePass123!

// Response 200
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}

// Error 401
{
  "detail": "Invalid credentials"
}
```

#### POST /auth/refresh
```json
// Request
{
  "refresh_token": "eyJ..."
}

// Response 200
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### POST /auth/logout
```json
// Request Header
Authorization: Bearer eyJ...

// Request Body
{
  "refresh_token": "eyJ..."
}

// Response 200
{
  "message": "Successfully logged out"
}
```

### Inventory Endpoints

#### GET /inventory
```
Query Params:
- page: int = 1
- page_size: int = 20 (max 100)
- search: str (searches name and sku)
- category: str
- supplier: str
- low_stock: bool (quantity < 10)
- sort_by: str = "created_at" (name|sku|quantity|price|category|created_at)
- sort_order: str = "desc" (asc|desc)

Response 200:
{
  "items": [...],
  "total": 150,
  "page": 1,
  "page_size": 20,
  "pages": 8
}
```

#### GET /inventory/{id}
```json
// Response 200
{
  "id": "uuid",
  "name": "Office Chair",
  "sku": "CHAIR-001",
  "description": "Ergonomic office chair",
  "quantity": 25,
  "price": 299.99,
  "category": "Furniture",
  "supplier": "ACME Corp",
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}

// Error 404
{
  "detail": "Item not found"
}
```

#### POST /inventory (admin only)
```json
// Request
{
  "name": "Office Chair",
  "sku": "CHAIR-001",
  "description": "Ergonomic office chair",
  "quantity": 25,
  "price": 299.99,
  "category": "Furniture",
  "supplier": "ACME Corp"
}

// Response 201
{ /* full item object */ }

// Error 409
{
  "detail": "SKU already exists"
}
```

#### PUT /inventory/{id} (admin only)
```json
// Request (partial update supported)
{
  "quantity": 30,
  "price": 279.99
}

// Response 200
{ /* updated item object */ }
```

#### DELETE /inventory/{id} (admin only)
```json
// Response 200
{
  "message": "Item deleted successfully"
}

// Error 404
{
  "detail": "Item not found"
}
```

### Health Endpoint

#### GET /health
```json
// Response 200
{
  "status": "healthy",
  "database": "connected",
  "version": "1.0.0",
  "timestamp": "2025-01-01T00:00:00Z"
}
```

### Complete Endpoint List
| Method | Path | Auth | Role | Description |
|--------|------|------|------|-------------|
| POST | /api/v1/auth/register | No | Any | Register user |
| POST | /api/v1/auth/login | No | Any | Login |
| POST | /api/v1/auth/refresh | No | Any | Refresh token |
| POST | /api/v1/auth/logout | Yes | Any | Logout |
| GET | /api/v1/auth/me | Yes | Any | Get current user |
| GET | /api/v1/inventory | Yes | Any | List inventory |
| POST | /api/v1/inventory | Yes | Admin | Create item |
| GET | /api/v1/inventory/{id} | Yes | Any | Get item |
| PUT | /api/v1/inventory/{id} | Yes | Admin | Update item |
| DELETE | /api/v1/inventory/{id} | Yes | Admin | Delete item |
| GET | /health | No | Any | Health check |

### HTTP Status Codes Used
| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 204 | No Content |
| 400 | Bad Request / Validation Error |
| 401 | Unauthorized (missing/invalid token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Not Found |
| 409 | Conflict (duplicate SKU/email) |
| 422 | Unprocessable Entity (Pydantic validation) |
| 429 | Too Many Requests |
| 500 | Internal Server Error |

---

## 9. Authentication & Authorization Flow

### Registration Flow
```
Client → POST /auth/register
    → Validate input (Pydantic)
    → Check email/username uniqueness
    → Hash password (bcrypt, rounds=12)
    → Save user to DB
    → Return UserResponse (no password)
```

### Login Flow
```
Client → POST /auth/login (form data)
    → Look up user by username
    → Verify password hash
    → Generate access token (JWT, 30min expiry)
    → Generate refresh token (JWT, 7 days expiry)
    → Store refresh token hash in DB
    → Return TokenResponse
```

### Request Authentication Flow
```
Client → API Request with Authorization: Bearer {access_token}
    → FastAPI dependency: get_current_user()
    → Extract token from header
    → Decode JWT (verify signature, expiry)
    → Load user from DB
    → Inject user into endpoint
```

### Authorization Flow (RBAC)
```
get_current_user() → User with role
    → require_admin() dependency
        → If user.role != 'admin': raise 403 Forbidden
        → Else: proceed
```

### Token Refresh Flow
```
Client → POST /auth/refresh {refresh_token}
    → Decode refresh token
    → Check not expired
    → Check not revoked in DB
    → Generate new access token
    → Rotate refresh token (revoke old, issue new)
    → Return new tokens
```

### Logout Flow
```
Client → POST /auth/logout {refresh_token}
    → Mark refresh token as revoked in DB
    → Return success
```

---

## 10. Environment Variables

### Backend `.env.example`
```env
# === Database ===
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/inventory_db
DATABASE_ECHO=false

# === JWT ===
JWT_SECRET_KEY=
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# === App ===
APP_ENV=development
APP_VERSION=1.0.0
DEBUG=true
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# === Security ===
BCRYPT_ROUNDS=12
RATE_LIMIT_PER_MINUTE=60

# === Logging ===
LOG_LEVEL=INFO

# === AWS (for production) ===
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=us-east-1
AWS_S3_BUCKET=

# === Optional AI Keys (for future features) ===
OPENAI_API_KEY=
GEMINI_API_KEY=
GOOGLE_API_KEY=
```

### Frontend `.env.example`
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=Inventory Manager
VITE_APP_VERSION=1.0.0
VITE_LOW_STOCK_THRESHOLD=10
```

---

## 11. Docker Architecture

### Services
```yaml
services:
  db:
    image: postgres:16-alpine
    # PostgreSQL database

  backend:
    build: ./backend
    depends_on: [db]
    # FastAPI + uvicorn

  frontend:
    build: ./frontend
    depends_on: [backend]
    # React + Nginx

  nginx:
    image: nginx:alpine
    # Reverse proxy
    # Routes /api/* → backend
    # Routes /* → frontend
```

### Network
- All services on `inventory-network` bridge network
- Frontend only exposes port 80/443 externally
- Backend only accessible via Nginx
- DB only accessible within network

### Volumes
- `postgres_data`: persistent DB storage
- Backend source mounted in dev mode

### Backend Dockerfile Strategy
```
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Run migrations then start server
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
```

### Frontend Dockerfile Strategy
```
# Stage 1: Build
FROM node:20-alpine AS builder
RUN npm ci && npm run build

# Stage 2: Serve
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
```

---

## 12. CI/CD Architecture

### GitHub Actions Workflow (`.github/workflows/ci.yml`)

#### Triggers
- Push to `main`, `develop`
- Pull requests to `main`

#### Jobs

**1. backend-lint**
- Setup Python 3.12
- Install dev dependencies
- Run `black --check`
- Run `isort --check`
- Run `flake8`

**2. backend-test**
- Setup Python 3.12
- Start PostgreSQL service
- Run migrations
- Run `pytest --cov --cov-report=xml`
- Upload coverage to Codecov

**3. frontend-check**
- Setup Node 20
- `npm ci`
- `npm run lint` (ESLint)
- `npm run type-check` (tsc --noEmit)
- `npm run build`

**4. docker-build** (on push to main)
- Build backend image
- Build frontend image
- Tag with commit SHA

**5. deploy** (manual trigger or tag)
- SSH to EC2
- Pull latest images
- Run docker compose up -d

---

## 13. AWS Deployment

### Architecture
```
Internet
    │
    ▼
Route 53 (DNS)
    │
    ▼
EC2 (t3.small minimum)
├── Nginx (port 80/443)
│   ├── → /api/* → localhost:8000 (FastAPI)
│   └── → /* → /var/www/html (React build)
├── FastAPI (uvicorn, port 8000)
└── PostgreSQL (RDS or local, port 5432)
```

### EC2 Setup Steps
1. Launch Ubuntu 22.04 EC2 (t3.small+)
2. Security groups: allow 22, 80, 443
3. Install Docker + Docker Compose
4. Clone repository
5. Copy `.env` files with production values
6. `docker compose -f docker-compose.prod.yml up -d`
7. Configure Nginx for SSL via Certbot

### Nginx Config (Production)
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location / {
        root /usr/share/nginx/html;
        try_files $uri /index.html;
    }
}
```

### SSL with Certbot
```bash
sudo certbot --nginx -d yourdomain.com
```

---

## 14. Testing Strategy

### Test Types
| Type | Tool | Target |
|------|------|--------|
| Unit tests | pytest | Services, utilities |
| Integration tests | pytest + TestClient | API endpoints |
| Auth tests | pytest | JWT, RBAC |
| Coverage | pytest-cov | 85%+ |

### Test Structure
```python
# conftest.py - shared fixtures
- test database session
- test client
- admin user fixture
- viewer user fixture
- admin auth headers
- viewer auth headers
- sample inventory items

# test_auth.py
- test_register_success
- test_register_duplicate_email
- test_login_success
- test_login_invalid_credentials
- test_refresh_token
- test_logout
- test_get_current_user

# test_inventory.py
- test_create_item_as_admin
- test_create_item_as_viewer_forbidden
- test_get_all_items
- test_get_item_by_id
- test_update_item_as_admin
- test_delete_item_as_admin
- test_search_items
- test_filter_by_category
- test_low_stock_filter
- test_pagination
- test_sorting
```

### Run Commands
```bash
# All tests
pytest

# With coverage
pytest --cov=app --cov-report=term-missing --cov-report=html

# Specific file
pytest tests/test_inventory.py -v

# Minimum coverage gate
pytest --cov=app --cov-fail-under=85
```

---

## 15. Security Considerations

| Area | Implementation |
|------|----------------|
| Password Storage | bcrypt with 12 rounds |
| JWT Signing | HS256 with strong secret (min 32 chars) |
| Token Rotation | Refresh tokens rotated on each use |
| SQL Injection | SQLAlchemy ORM (parameterized queries) |
| Input Validation | Pydantic v2 strict validation |
| CORS | Explicit allowed origins list |
| Rate Limiting | slowapi (Redis or in-memory) |
| Secure Headers | X-Content-Type-Options, X-Frame-Options |
| Env Variables | Never hardcoded, .env excluded from git |
| HTTPS | SSL/TLS via Nginx + Certbot |

---

## 16. Error Handling Strategy

### Custom Exceptions
```python
class AppException(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail

class NotFoundError(AppException): ...
class ConflictError(AppException): ...
class UnauthorizedError(AppException): ...
class ForbiddenError(AppException): ...
class ValidationError(AppException): ...
```

### Global Exception Handlers
```python
@app.exception_handler(AppException)
async def app_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )
```

---

## 17. Logging Strategy

### Configuration
- **Format:** JSON structured logs
- **Level:** Configurable via `LOG_LEVEL` env var
- **Output:** stdout (captured by Docker/CloudWatch)

### Log Fields
```json
{
  "timestamp": "2025-01-01T00:00:00Z",
  "level": "INFO",
  "message": "Request completed",
  "method": "GET",
  "path": "/api/v1/inventory",
  "status_code": 200,
  "duration_ms": 45,
  "user_id": "uuid"
}
```

### Middleware Logging
- Log every request: method, path, status, duration
- Log errors with stack traces
- Do NOT log passwords or tokens

---

## 18. Pagination, Filtering, Sorting

### Pagination
```
GET /inventory?page=2&page_size=20

Response:
{
  "items": [...],
  "total": 150,
  "page": 2,
  "page_size": 20,
  "pages": 8
}
```

### Filtering
```
GET /inventory?category=Furniture&supplier=ACME&low_stock=true
```

### Search
```
GET /inventory?search=chair
# Searches name and sku with ILIKE %search%
```

### Sorting
```
GET /inventory?sort_by=price&sort_order=asc
# Valid sort_by: name, sku, quantity, price, category, created_at
# Valid sort_order: asc, desc
```

---

## 19. Validation Strategy

### Backend (Pydantic v2)
- Required fields validated automatically
- String lengths enforced (name: 1-255, sku: 1-100)
- Numeric constraints (quantity >= 0, price >= 0)
- Email format validation
- Password strength: min 8 chars
- Enum validation for role, sort_by, sort_order

### Frontend (Zod + React Hook Form)
- Form-level validation before API call
- Real-time field-level error display
- API error display in form or toast

---

## 20. Rate Limiting Strategy

### Implementation
- Library: `slowapi` (FastAPI compatible)
- Default: 60 requests/minute per IP
- Auth endpoints: 10 requests/minute per IP (stricter)
- Header: `X-RateLimit-Limit`, `X-RateLimit-Remaining`
- Response 429 on exceeded

---

## 21. API Versioning Strategy

### URL Versioning
- All endpoints under `/api/v1/`
- Future: `/api/v2/` for breaking changes
- Version in router prefix: `APIRouter(prefix="/api/v1")`
- Swagger docs per version

---

## 22. Frontend State Management

### Auth State (React Context + Zustand)
```typescript
interface AuthState {
  user: User | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  login: (credentials) => Promise<void>;
  logout: () => void;
  refreshToken: () => Promise<void>;
}
```
- Persisted to localStorage (token only)
- Hydrated on app load
- Cleared on logout or 401

### Server State (React Query / TanStack Query)
- Inventory list: cached, auto-refetch
- Single item: cached per ID
- Mutations invalidate list cache
- Loading/error states from query

---

## 23. Frontend Route Protection

### ProtectedRoute
```typescript
// Checks: isAuthenticated
// If not: redirect to /login
// If yes: render Outlet
```

### AdminRoute
```typescript
// Checks: isAuthenticated AND user.role === 'admin'
// If not admin: redirect to /unauthorized
// If admin: render Outlet
```

### Route Map
```
/ → redirect to /dashboard
/login → LoginPage (public)
/register → RegisterPage (public)
/dashboard → DashboardPage (protected)
/inventory → InventoryListPage (protected)
/inventory/add → AddItemPage (admin only)
/inventory/:id → InventoryDetailPage (protected)
/inventory/:id/edit → EditItemPage (admin only)
/profile → ProfilePage (protected)
/unauthorized → UnauthorizedPage (public)
```

---

## 24. Theme System

### Color Palette
```css
:root {
  --color-primary: #2563EB;       /* Blue-600 */
  --color-primary-dark: #1D4ED8;  /* Blue-700 */
  --color-danger: #DC2626;        /* Red-600 */
  --color-danger-dark: #B91C1C;   /* Red-700 */
  --color-success: #16A34A;       /* Green-600 */
  --color-warning: #D97706;       /* Amber-600 */
  --color-white: #FFFFFF;
  --color-gray-50: #F9FAFB;
  --color-gray-100: #F3F4F6;
  --color-gray-900: #111827;
  --color-sidebar-bg: #1E293B;    /* Slate-800 */
  --color-sidebar-text: #CBD5E1;  /* Slate-300 */
}
```

### Typography
- Font family: Inter (Google Fonts)
- Scale: xs(12), sm(14), base(16), lg(18), xl(20), 2xl(24), 3xl(30)

### Component Tokens
- Border radius: 0.375rem (6px) buttons, 0.5rem (8px) cards
- Shadow: `shadow-sm` cards, `shadow-md` modals
- Transition: `transition-all duration-200`

---

## 25. Complete Folder Structure

```
inventory-management/
├── PROJECT_BLUEPRINT.md
├── README.md
├── docker-compose.yml
├── docker-compose.prod.yml
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── deps.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py
│   │   │       └── endpoints/
│   │   │           ├── auth.py
│   │   │           ├── inventory.py
│   │   │           └── health.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── exceptions.py
│   │   │   └── logging.py
│   │   ├── db/
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── inventory.py
│   │   │   └── refresh_token.py
│   │   ├── schemas/
│   │   │   ├── auth.py
│   │   │   ├── inventory.py
│   │   │   ├── user.py
│   │   │   └── common.py
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   └── inventory_service.py
│   │   ├── repositories/
│   │   │   ├── base_repo.py
│   │   │   ├── user_repo.py
│   │   │   ├── token_repo.py
│   │   │   └── inventory_repo.py
│   │   ├── middleware/
│   │   │   └── logging_middleware.py
│   │   └── utils/
│   │       └── pagination.py
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 001_initial_schema.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_inventory.py
│   │   └── test_health.py
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── Dockerfile
│   ├── .env.example
│   └── pyproject.toml
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── api/
│   │   │   ├── client.ts
│   │   │   ├── auth.ts
│   │   │   └── inventory.ts
│   │   ├── components/
│   │   │   ├── ui/
│   │   │   ├── layout/
│   │   │   └── inventory/
│   │   ├── contexts/
│   │   │   └── AuthContext.tsx
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── store/
│   │   ├── types/
│   │   └── utils/
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── .env.example
│   ├── .eslintrc.json
│   ├── .prettierrc
│   └── Dockerfile
└── nginx/
    ├── nginx.conf
    └── nginx.prod.conf
```

---

## 26. Implementation Phases

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | Blueprint document | ✅ Complete |
| 2 | Project initialization & folder structure | Next |
| 3 | Database models & Alembic migrations | |
| 4 | Authentication system | |
| 5 | RBAC authorization | |
| 6 | Inventory CRUD APIs | |
| 7 | Search/filter/pagination | |
| 8 | Frontend UI | |
| 9 | Frontend-Backend integration | |
| 10 | Test suite | |
| 11 | Dockerization | |
| 12 | GitHub Actions CI/CD | |
| 13 | AWS deployment setup | |
| 14 | Final cleanup | |

---

## 27. Local Run Commands

```bash
# Clone and setup
git clone <repo>
cd inventory-management

# Backend setup
cd backend
cp .env.example .env
# Fill in .env values
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt

# Start PostgreSQL (if not using Docker)
# Update DATABASE_URL in .env

# Run migrations
alembic upgrade head

# Start backend
uvicorn app.main:app --reload --port 8000

# Frontend setup (new terminal)
cd frontend
cp .env.example .env
npm install
npm run dev

# Docker (everything at once)
cd inventory-management
docker compose up --build

# Run tests
cd backend
pytest --cov=app --cov-report=term-missing -v

# Lint backend
black .
isort .
flake8 .

# Lint frontend
cd frontend
npm run lint
npm run type-check
```

---

## 28. Dependencies

### Backend `requirements.txt`
```
fastapi==0.111.0
uvicorn[standard]==0.30.1
sqlalchemy==2.0.31
asyncpg==0.29.0
alembic==1.13.1
pydantic==2.7.4
pydantic-settings==2.3.3
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.9
slowapi==0.1.9
httpx==0.27.0
```

### Backend `requirements-dev.txt`
```
pytest==8.2.2
pytest-asyncio==0.23.7
pytest-cov==5.0.0
httpx==0.27.0
black==24.4.2
isort==5.13.2
flake8==7.0.0
aiosqlite==0.20.0
```

### Frontend `package.json` key deps
```json
{
  "react": "^18.3.0",
  "react-dom": "^18.3.0",
  "react-router-dom": "^6.23.0",
  "@tanstack/react-query": "^5.40.0",
  "axios": "^1.7.2",
  "react-hook-form": "^7.51.5",
  "zod": "^3.23.8",
  "zustand": "^4.5.2",
  "lucide-react": "^0.390.0",
  "react-hot-toast": "^2.4.1",
  "tailwindcss": "^3.4.4",
  "typescript": "^5.4.5",
  "vite": "^5.3.0"
}
```

---

## 29. Future Improvements

| Feature | Priority |
|---------|----------|
| Email verification on register | Medium |
| Password reset via email | High |
| Audit log table | Medium |
| Export inventory as CSV/PDF | Medium |
| Image upload per item (S3) | Low |
| Barcode/QR code generation | Low |
| Real-time stock alerts (WebSocket) | Low |
| Redis caching layer | Medium |
| GraphQL API alternative | Low |
| Multi-tenant support | Low |
| Inventory transaction history | High |
| Supplier management module | Medium |
| Purchase order management | Medium |
| Dashboard analytics charts | High |
| Mobile app (React Native) | Low |

---

*Blueprint generated for Inventory Management REST API v1.0.0*
*This document is the single source of truth. All implementation must follow this specification.*
