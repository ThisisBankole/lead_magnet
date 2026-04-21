# email_to_client_friction_scorecard

An interactive lead magnet app that calculates an email-to-client friction score to reveal bottlenecks, delays, and confusion clients experience during document submission processes.

## Tech stack
- Backend: FastAPI (Python 3.11), SQLAlchemy 2.0, SQLite, httpx
- Frontend: Streamlit (Python 3.11), Plotly for charts
- DevOps: Docker Compose, multi-service container orchestration

## Quick start
1. Clone the repo and navigate to the `orangey_demo/lead_magnet_app` folder.
2. Ensure Docker and Docker Compose are installed and running.
3. Copy `.env.example` to `.env` in the `devops/` folder and set any required environment variables.
4. From the `devops/` folder, run:
```bash
docker-compose up --build
```
5. Access the frontend UI at `http://localhost:8501` (Streamlit) and the backend API at `http://localhost:8000`.

## Project structure

```
lead_magnet_app/
├── backend/
│   ├── database.py           # Async SQLite database models and session
│   ├── main.py               # FastAPI app entrypoint and routes
│   ├── models.py             # Pydantic schemas for request/response and lead data
│   ├── requirements.txt      # Backend Python dependencies
│   ├── backend_handoff.md    # Backend implementation summary
│
├── frontend/
│   ├── app.py                # Streamlit frontend app
│   ├── api_client.py         # Frontend API client for backend calls
│   ├── requirements.txt      # Frontend Python dependencies (Streamlit, Plotly)
│   ├── frontend_handoff.md   # Frontend implementation summary
│
├── devops/
│   ├── Dockerfile            # Multi-stage Dockerfile for backend + frontend
│   ├── docker-compose.yml    # Docker Compose config for multi-service
│   ├── start.sh              # Startup script
│   ├── .env.example          # Template for environment variables
│   ├── README.md             # DevOps instructions
│
├── requirements.md           # Project requirements and specs
├── build_log.jsonl           # Build logs and metadata

```
