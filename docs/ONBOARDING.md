# Junior Python Developer Onboarding Plan (2 Weeks)

This plan helps a junior Python developer get productive with the Lead Magnet App project.

---

### Week 1: Understand the project and backend basics

**Day 1: Introduction & Environment Setup**
- Objectives:
  - Understand project overview and goals
  - Set up dev environment (Python, Docker, VS Code)
- Files to read:
  - `requirements.md` (project overview, input/output)
  - `README.md` (if generated)
- Task:
  - Clone repo, build and run with Docker Compose
- Definition of done:
  - App runs locally and frontend UI is accessible at localhost:8501

**Day 2: Backend Exploration — FastAPI Basics**
- Objectives:
  - Learn FastAPI basics and project structure
  - Understand main routes and data flow
- Files to read:
  - `backend/main.py`
  - `backend/models.py`
- Task:
  - Identify and document backend endpoints and schemas
- Definition of done:
  - Can explain what each endpoint does and input/output formats

**Day 3: Backend Logic — Friction Calculation**
- Objectives:
  - Understand friction score calculation logic and rules
- Files to read:
  - `backend/main.py` (calculate_result function)
- Task:
  - Write a summary of calculation process including weights and multipliers
- Definition of done:
  - Can describe how inputs map to scores and final result segments

**Day 4: Database Integration**
- Objectives:
  - Understand SQLite persistence and model relationships
- Files to read:
  - `backend/database.py`
  - `backend/models.py` (LeadCreate model)
- Task:
  - Draw ER diagram of the Lead table and explain fields
- Definition of done:
  - Can describe where and how leads are stored and updated

**Day 5: ConvertKit Integration & Email Capture**
- Objectives:
  - Learn how lead emails are captured and synced with ConvertKit
- Files to read:
  - `backend/main.py` (POST /leads endpoint)
- Task:
  - Explain with comments or notes how ConvertKit API calls are handled
- Definition of done:
  - Understand retry, error handling and status update logic

---

### Week 2: Frontend & Integration + Hands-on

**Day 6: Frontend Overview & Session State**
- Objectives:
  - Understand Streamlit basics and app structure
  - Learn session state management
- Files to read:
  - `frontend/app.py`
- Task:
  - Map out app states and what UI elements each shows
- Definition of done:
  - Can describe the three-state email gate flow

**Day 7: Frontend API Client & Backend Calls**
- Objectives:
  - Learn how frontend calls backend APIs
- Files to read:
  - `frontend/api_client.py`
  - `frontend/app.py` (usage of api_client)
- Task:
  - Implement a mock backend and simulate API calls
- Definition of done:
  - Can fetch results and handle errors properly in frontend

**Day 8: Frontend UI and Charts**
- Objectives:
  - Understand use of Plotly charts for result display
- Files to read:
  - `frontend/app.py` (chart rendering functions)
- Task:
  - Modify a chart style or add a new metric visualization
- Definition of done:
  - Chart updates are reflected correctly and maintain styling tokens

**Day 9: End-to-End Lead Capture Flow**
- Objectives:
  - Trace full user flow from input to full result unlock
- Files to read:
  - `frontend/app.py` (state transitions and email gate)
  - `backend/main.py` (POST /leads and calculation)
- Task:
  - Verify correct state transitions and backend integration manually
- Definition of done:
  - Can demonstrate submission of input, teaser, email unlock, and full results

**Day 10: Bug Fix & Feature Improvement**
- Objectives:
  - Make a small bug fix or add a minor feature
- Task:
  - Pick from issue tracker or add a validation improvement
- Definition of done:
  - Changes are tested, committed, and do not break existing flows

---

**Day 11-14: Guided project work and mentorship**
- Work on small tickets, refactoring, automated testing, or performance improvements
- Pair programming sessions
- Review and deepen understanding of codebase

---

This plan is structured to build skills incrementally while familiarizing with full stack and flow of the lead magnet app.