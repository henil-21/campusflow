# DESIGN.md — CampusFlow Backend

## 1. Architecture Overview
CampusFlow is a RESTful backend API built with **FastAPI** and **SQLAlchemy**, backed by a **PostgreSQL** database hosted on **Supabase** and deployed on **Render**.

```text
Client / Swagger UI (/docs)
         │
         ▼
   FastAPI App (Render)
   ├── CORS Middleware
   ├── Routers (/auth, /clubs, /events, /registrations)
   ├── Core Security & Dependencies (JWT Auth, RBAC)
   └── Pydantic Schemas (Request/Response Validation)
         │
         ▼
   SQLAlchemy ORM + Alembic Migrations
         │
         ▼
   PostgreSQL (Supabase Session Pooler, SSL)
```

- **Separation of concerns:**
  - `app/models/` — SQLAlchemy ORM models defining database tables and relationships.
  - `app/schemas/` — Pydantic schemas for strict input validation and response serialization.
  - `app/routers/` — Route handlers grouped by domain (`auth`, `clubs`, `events`, `registrations`).
  - `app/core/` — Password hashing, JWT generation/verification, and FastAPI dependency injection (`get_current_user`, role checks).
  - `alembic/` — Version-controlled database schema migrations.

---

## 2. Database Design
CampusFlow uses four core relational tables with UUID primary keys:

### `users`
| Column | Type | Constraints | Notes |
| --- | --- | --- | --- |
| `id` | `UUID` | PK | Default generated |
| `name` | `VARCHAR` | Not Null | Full name |
| `email` | `VARCHAR` | Unique, Not Null | Login identifier |
| `password_hash` | `VARCHAR` | Not Null | Bcrypt hash |
| `role` | `ENUM` | Not Null | `student`, `organizer`, `admin` |
| `reg_number` | `VARCHAR` | Unique, Nullable | Campus registration number |
| `branch` | `VARCHAR` | Nullable | Academic branch |
| `created_at` | `TIMESTAMPTZ` | Not Null | Account creation timestamp |

### `clubs`
| Column | Type | Constraints | Notes |
| --- | --- | --- | --- |
| `id` | `UUID` | PK | Default generated |
| `name` | `VARCHAR` | Not Null | Club display name |
| `slug` | `VARCHAR` | Unique, Not Null | URL-friendly identifier |
| `description` | `TEXT` | Nullable | Club overview |
| `category` | `VARCHAR` | Not Null | e.g., `technical`, `cultural` |

### `events`
| Column | Type | Constraints | Notes |
| --- | --- | --- | --- |
| `id` | `UUID` | PK | Default generated |
| `club_id` | `UUID` | FK → `clubs.id` | Hosting club |
| `title` | `VARCHAR` | Not Null | Event name |
| `description` | `TEXT` | Nullable | Event details |
| `category` | `VARCHAR` | Not Null | e.g., `workshop` |
| `venue` | `VARCHAR` | Not Null | Campus location |
| `start_time` / `end_time` | `TIMESTAMPTZ` | Not Null | Event schedule |
| `registration_deadline` | `TIMESTAMPTZ` | Not Null | Cutoff time |
| `capacity` | `INTEGER` | Not Null | Max registrations |
| `status` | `VARCHAR` | Not Null | e.g., `published` |
| `requires_approval` | `BOOLEAN` | Not Null | Default `false` |

### `registrations`
| Column | Type | Constraints | Notes |
| --- | --- | --- | --- |
| `id` | `UUID` | PK | Default generated |
| `user_id` | `UUID` | FK → `users.id` | Registered student |
| `event_id` | `UUID` | FK → `events.id` | Target event |
| `ticket_code` | `VARCHAR` | Unique, Not Null | Generated `CF-XXXXXXXX` code |
| `created_at` | `TIMESTAMPTZ` | Not Null | Registration timestamp |

**Relationships:**
- **Club → Events (1:N):** One club can host multiple events.
- **User ↔ Events (M:N via `registrations`):** Users can register for multiple events, and each event can have multiple registered users.

---

## 3. API Structure

| Domain | Method | Endpoint | Auth / Role | Purpose |
| --- | --- | --- | --- | --- |
| **Health** | `GET` | `/` | Public | Service health check |
| **Auth** | `POST` | `/auth/register` | Public | Create account (`409` on duplicate email or `reg_number`) |
| **Auth** | `POST` | `/auth/login` | Public | Verify credentials and issue JWT |
| **Auth** | `GET` | `/auth/me` | Authenticated | Get current user profile |
| **Clubs** | `GET` | `/clubs` | Public | List all clubs |
| **Clubs** | `GET` | `/clubs/{club_id}` | Public | Get single club details |
| **Clubs** | `POST` | `/clubs` | Organizer / Admin | Create a new club |
| **Events** | `GET` | `/events` | Public | List/filter events (`category`, `status`, `club_id`) |
| **Events** | `GET` | `/events/{event_id}` | Public | Get single event details |
| **Events** | `POST` | `/events` | Organizer / Admin | Create a new event |
| **Events** | `PATCH` | `/events/{event_id}` | Organizer / Admin | Update event details |
| **Registrations** | `POST` | `/events/{event_id}/register` | Authenticated | Register for an event (capacity check + ticket code) |
| **Registrations** | `GET` | `/registrations/me` | Authenticated | List current user's registrations |
| **Registrations** | `DELETE` | `/events/{event_id}/register` | Authenticated | Cancel registration |

---

## 4. Key Decisions
- **FastAPI + Pydantic:** Chosen for automatic OpenAPI/Swagger UI generation (`/docs`), strong request/response typing, and straightforward dependency injection for auth.
- **JWT with RBAC:** Stateless authentication keeps the API easy to deploy and scale horizontally on Render without server-side session storage.
- **Supabase Session Pooler (SSL):** Used instead of a local database so the deployed Render service connects reliably over PostgreSQL with `sslmode=require`.
- **Alembic for migrations:** Keeps schema changes versioned and reproducible rather than relying on manual SQL edits.
- **Explicit conflict handling (`409 Conflict`):** Checking duplicate `email` and `reg_number` values before committing prevents raw database `IntegrityError` / `500` responses.
- **Environment-based configuration:** All secrets (`DATABASE_URL`, `SECRET_KEY`) live in `.env` locally and Render environment variables in production—never committed to Git.

---

## 5. Assumptions & Limitations
- **Free-tier hosting:** Render's free tier spins down after inactivity, so the first request after a pause generally takes ~30–50 seconds to wake up.
- **No frontend included:** Testing and evaluation are intended through the interactive Swagger UI (`/docs`).
- **Role assignment on registration:** For easy club-test evaluation, `role` can be chosen during `POST /auth/register`. In a production campus deployment, organizer/admin roles would be locked down and assigned by an existing admin or via SSO.
- **Club/Event deletion:** Delete endpoints for clubs and events are intentionally omitted for this version to avoid accidental cascading removals of linked registrations.