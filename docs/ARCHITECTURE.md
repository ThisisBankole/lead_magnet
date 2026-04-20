# Architecture Guide

This document provides an overview of the Email-to-Client Friction Scorecard app architecture.

---

## System Overview

The app consists of two loosely coupled services:

```
+-------------+             HTTP REST API               +-------------+
|  Frontend   |  <--------------------------->         |  Backend    |
|  Streamlit  |                                     |  FastAPI    |
|  UI & Flow  |                                     |  Logic & DB |
+-------------+                                     +-------------+
       |                                                    |
       |                Docker Compose network               |
       +----------------------------------------------------+

Database: SQLite (file-based) used by backend service

Third-party integration: ConvertKit for email list management
```

## Backend Architecture

- Built with FastAPI (Python 3.11)
- Asynchronous SQLite database access via SQLAlchemy 2.0
- REST API:
  - `GET /health` for health checks
  - `POST /calculate` to compute friction score from inputs
  - `POST /leads` to capture lead emails and sync with ConvertKit
- Core logic implements weight-based scoring and multiplier calculation
- Persist lead emails and scores; handle duplicate updates

## Frontend Architecture

- Built with Streamlit (Python 3.11)
- Implements the interactive three-state email gate UI:
  - State 1: Input form
  - State 2: Teaser result with partial journey map and email capture
  - State 3: Full report unlocked after email submission
- Uses Plotly for charts (gauge, bar charts, line charts)
- Manages UI state with `st.session_state`

## Frontend-Backend Communication

- Frontend reads backend API base URL from environment variable `API_BASE_URL` (default `http://localhost:8000`)
- Uses Python `requests` library in `frontend/api_client.py` to consume backend endpoints:
  - `GET /health` to verify backend availability
  - `POST /calculate` to send user form inputs and receive friction score results
  - `POST /leads` to submit lead email data for persistence and mailing list sync
- All data exchanged in JSON format, following defined Pydantic models on backend

---

This dual-service architecture enables scalable, testable, and maintainable separation of concerns between UI interaction and core business logic operations.