# AI Use Disclosure

I used **Gemini** as a helper while building **CampusFlow**—mostly to speed up debugging, sanity-check my deployment steps, and polish the documentation.

## What I Used Gemini For
- **Debugging:** Reading through tracebacks and figuring out fixes faster (for example, catching the `UniqueViolation` on `reg_number` in `POST /auth/register` so it returns `409 Conflict` instead of a `500`, plus cleaning up a few CORS and model mismatches).
- **Git & Deployment:** Double-checking `.gitignore` setup, resolving a cached GitHub credential mismatch on macOS, and walking through Render + Supabase Session Pooler configuration.
- **Docs & Sample Data:** Structuring `README.md`, putting together realistic sample club/event payloads to seed the database, and drafting this file.

## What I Did Myself
- Designed the schema, wrote the FastAPI routes (`Auth`, `Clubs`, `Events`, `Registrations`), and set up Alembic migrations and JWT role-based access control.
- Created and managed the Supabase PostgreSQL database, cleaned up old test rows, and kept all secrets out of Git in environment variables.
- Deployed the API to Render and manually tested the live endpoints through Swagger UI (`/docs`).