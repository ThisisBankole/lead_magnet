# Lead Magnet App Frontend Handoff

## Framework
- Streamlit (app entry point: `app.py`)

## Frontend Components
- `app.py` implements the three-state email gate with the required teaser/full result split.
- `api_client.py` centralises backend calls for health checks, calculation, and lead capture.
- `requirements.txt` lists the dependencies for the Streamlit UI.

## Design Highlights
- All colours, fonts, and chart themeing follow the provided design tokens (Inter, palette of primary/accent/warning/danger/success).
- Result screens prioritise Plotly charts (gauge, horizontal bars, trend line) for a polished, high-impact view.

## API Endpoints Consumed
1. `GET /health` — ensures the backend is available before loading the UI.
2. `POST /calculate` — triggered on form submission to compute the friction score and journey breakdown.
3. `POST /leads` — triggered once the email gate form is completed.

## Notes
- Requires backend to expose `API_BASE_URL` environment variable if not running against default `http://backend:8000`.
- The session handles gate states explicitly and reruns the app after each transition.
