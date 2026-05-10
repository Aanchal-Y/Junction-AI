# Deploying Junction AI to Vercel

The repo is already configured for Vercel — the Flask backend is exposed as a
single Python serverless function (`api/index.py`) and the static frontend is
bundled alongside it via `vercel.json`.

## One-time setup

1. Install the Vercel CLI:
   ```bash
   npm i -g vercel
   ```
2. Log in:
   ```bash
   vercel login
   ```

## Deploy

From the project root:

```bash
vercel            # preview deploy
vercel --prod     # production deploy
```

Vercel will pick up `vercel.json`, install `requirements.txt`, and route every
request to the Flask app.

## Environment variables

Set these in **Project → Settings → Environment Variables** on the Vercel
dashboard (or `vercel env add`):

| name              | required | purpose                                          |
| ----------------- | -------- | ------------------------------------------------ |
| `SECRET_KEY`      | yes      | Flask secret. Use a long random string.          |
| `JWT_SECRET`      | yes      | JWT signing key. Use a long random string.       |
| `TOMTOM_API_KEY`  | optional | Live traffic data. Falls back to simulation.     |
| `MONGO_URI`       | optional | Persists users/locations. In-memory if unset.    |
| `MONGO_DB_NAME`   | optional | Mongo database name (default `junction_ai`).     |
| `CORS_ORIGINS`    | optional | Comma-separated origins. Default `*`.            |

> **Heads-up on persistence.** Without `MONGO_URI`, signups, saved locations
> and recent searches use an in-memory store. On Vercel each serverless
> invocation may run in a fresh process, so accounts will _not_ survive across
> requests. Point `MONGO_URI` at a real MongoDB Atlas cluster for production.

## What's in the deploy

- `api/index.py` — Vercel entry point; wraps the Flask app.
- `vercel.json` — routes `/(.*)` to the function and bundles `backend/` +
  `frontend/` via `includeFiles`.
- `requirements.txt` — Python dependencies (mirrors `backend/requirements.txt`).
- The Flask app's background phase-ticker thread is auto-disabled when the
  `VERCEL` env var is present (set by `api/index.py`).
