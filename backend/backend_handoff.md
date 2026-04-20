# Backend Handoff

## Summary
- Built FastAPI backend with POST /calculate and POST /leads endpoints.
- Added SQLite persistence, including leads table, and ConvertKit sync logic.
- Implemented weight-based friction scoring plus email burden multipliers.

## API Endpoints
1. **GET /health** - simple status check.
2. **POST /calculate** - accepts required form inputs, returns score band response.
3. **POST /leads** - captures lead data, syncs with ConvertKit, persists record.

## Models
- `FrictionRequest`/`FrictionResponse` for calculate route.
- `LeadCreate`/`LeadResponse` for leads capture.

## Database
- SQLite (app.db)
- `leads` table with unique email, segment, score, payload, convertkit status,
  created timestamp.

## Validation
- Every Python file validated with py_compile/import checks.
- requirements.txt validated via `validate_requirements_txt`.
