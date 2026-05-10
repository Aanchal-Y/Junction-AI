# Junction AI

Junction AI is a full-stack intelligent traffic management dashboard for monitoring urban junctions, simulating adaptive signal control, and visualizing real-time traffic flow. The project combines a Flask backend, a vanilla JavaScript frontend, and TomTom Maps to present live junction health, predictive congestion insights, and emergency pre-emption in one place.

## Overview

The dashboard is built to help users:

- inspect live traffic density at monitored junctions
- view an animated junction simulator with signal phases
- see 15-minute congestion forecasts
- trigger and simulate emergency green-wave pre-emption
- manage saved locations and recent searches per user
- switch between multiple Indian cities without reloading the page

## Tech Stack

### Backend

- Flask 3.0
- flask-cors
- requests
- bcrypt
- PyJWT
- pymongo

### Frontend

- HTML5
- CSS3
- Vanilla JavaScript
- TomTom Maps SDK for Web
- Google Fonts: Instrument Serif, Outfit, JetBrains Mono

### Data and Auth

- MongoDB when `MONGO_URI` is configured
- thread-safe in-memory fallback when Mongo is unavailable
- bcrypt-hashed passwords
- HS256 JWT authentication
- browser `localStorage` for session persistence on the client

### AI / Traffic Logic

- adaptive signal optimization
- congestion forecasting with trend smoothing
- emergency pre-emption / green-wave simulation
- multi-city junction data model

## Key Features

- multi-page frontend: Home, About, Contact, Login, Signup, Dashboard
- protected dashboard with authenticated routes
- live junction visualizer with animated cars and signal lights
- TomTom live map with traffic overlay and markers
- city switcher with automatic center/zoom updates
- saved locations and recent searches per user
- automatic traffic state refresh and emergency handling
- dark and light themes with persisted preferences

## Project Structure

```text
junction-ai/
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── requirements.txt
│   ├── controllers/
│   ├── routes/
│   ├── services/
│   ├── models/
│   ├── middleware/
│   └── data/
└── frontend/
    ├── index.html
    ├── about.html
    ├── contact.html
    ├── login.html
    ├── signup.html
    ├── dashboard.html
    ├── css/
    └── js/
```

## Local Setup

1. Install the Python dependencies from `backend/requirements.txt`.
2. Create a local `.env` file in the project root.
3. Add your private runtime values there, such as `TOMTOM_API_KEY`, `SECRET_KEY`, `JWT_SECRET`, and optionally `MONGO_URI`.
4. Run the project with `run.bat` on Windows or `run.sh` on macOS/Linux.

## Environment Variables

- `TOMTOM_API_KEY` - required for TomTom map and traffic APIs
- `SECRET_KEY` - Flask secret key
- `JWT_SECRET` - JWT signing secret
- `MONGO_URI` - optional MongoDB connection string
- `CORS_ORIGINS` - allowed frontend origins
- `DEBUG` - Flask debug flag

## API Surface

### Public

- `GET /api/health`
- `GET /api/config`
- `GET /api/traffic/cities`
- `GET /api/traffic/<city>/junctions`
- `GET /api/traffic/<city>/overview`
- `GET /api/traffic/<city>/metrics`
- `GET /api/traffic/<city>/junction/<jid>`
- `GET /api/traffic/<city>/junction/<jid>/snapshot`
- `POST /api/traffic/<city>/junction/<jid>/emergency`

### Auth

- `POST /api/auth/signup`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/auth/verify`

### Protected

- `GET /api/user/profile`
- `GET /api/locations`
- `POST /api/locations`
- `DELETE /api/locations/<id>`
- `GET /api/searches`
- `POST /api/searches`
- `POST /api/searches/clear`

## Notes

- `.env` is intentionally excluded from version control so API keys and secrets are never committed.
- If you want to persist data across restarts, point `MONGO_URI` at a MongoDB instance.

## License

No license file is included yet.
