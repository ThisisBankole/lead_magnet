#!/bin/bash
set -e
# Copy .env.example to .env if no .env exists yet
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example — add your CONVERTKIT credentials before use."
fi
docker compose up --build -d --wait
echo "Backend:  http://localhost:8000"
echo "API docs: http://localhost:8000/docs"
echo "Frontend: http://localhost:8501"
