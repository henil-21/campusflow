# CampusFlow — Backend API

A REST API for campus club management, event discovery, registrations (with unique ticket codes), and saved events, built with **FastAPI**, **SQLAlchemy**, and **PostgreSQL (Supabase)**.

## Live Deployment
- **Base URL:** 'https://campusflow-dapf.onrender.com'
- **Interactive Swagger Docs:** 'https://campusflow-dapf.onrender.com\docs'
- **Health Check:** `GET /`

*(Note: Hosted on Render's free tier—the first request after inactivity may take ~30–50 seconds to wake up.)*

## Tech Stack
- **Backend:** Python, FastAPI, Pydantic
- **Database & ORM:** PostgreSQL (Supabase Session Pooler), SQLAlchemy, Alembic
- **Auth:** JWT (`python-jose` / PyJWT) with Role-Based Access Control (`student`, `organizer`, `admin`)
- **Deployment:** Render

## Core Features & Endpoints
- **Auth:** `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- **Clubs:** `GET /clubs`, `GET /clubs/{club_id}`, `POST /clubs` *(Organizer/Admin only)*
- **Events:** `GET /events` *(filter by `category`, `status`, `club_id`)*, `GET /events/{event_id}`, `POST /events`, `PATCH /events/{event_id}` *(Organizer/Admin only)*
- **Registrations:** `POST /events/{event_id}/register` *(capacity check + unique `CF-XXXXXXXX` ticket code)*, `GET /registrations/me`, `DELETE /events/{event_id}/register`
- **Saved Events:** `POST /events/{event_id}/save`, `GET /saved-events/me`, `DELETE /events/{event_id}/save`

## Local Setup
1. Clone the repo and create a virtual environment:
   ```bash
   git clone [https://github.com/henil-21/campusflow.git](https://github.com/henil-21/campusflow.git)
   cd campusflow
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt