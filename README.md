# Smart Course Planner

A web-based academic scheduling tool featuring a Flask-based backend and a React-based frontend. Designed to help students build academic schedules while strictly enforcing prerequisite dependencies and credit limits.

## Key Technical Decisions

### 1. Architecture Structure
- **Modular Backend:** Uses Flask Blueprints separate routing by domain (`courses`, `plans`, `ai_advisor`), making the system easy to extend.
- **Centralized Validation Engine:** All core business logic (prerequisite checking, credit limits) is decoupled from the HTTP routing layer and lives in static `CourseValidator` methods. This allows validation rules to be reused across different endpoints (e.g., adding a single course vs validating an entire plan list).
- **Interface Safety:** Added a dedicated `request_validator.py` that enforces strict type-checking, length limits, and field existence at the API boundary, returning standardized JSON error responses before hitting business logic.
- **Dependency-Safe Deletion:** The system prevents the removal of a completed/planned course if another course later in the plan relies on it as a prerequisite. 

### 2. Simplicity & Correctness
- **State Management:** Relies on a clean relational schema (`Course`, `Plan`, `Prerequisite`). The frontend state is derived directly from the backend API responses rather than trying to perfectly sync complex dual-state logic.
- **Predictable Error Handling:** Registered global JSON error handlers (400, 404, 405, 500) so the API interface behaves predictably even during unhandled exceptions, rather than returning HTML traceback pages.

### 3. Change Resilience
- **Component Isolation:** The frontend uses pure CSS variables and modular component layouts. The backend relies on SQLAlchemy models that abstract the underlying database (SQLite locally, easily portable to Postgres).

## Project Structure

```text
backend/
├── app.py                      # Flask factory & error handlers
├── models/                     # SQLAlchemy Models
├── routes/                     # Blueprint API routes
├── validators/                 # Business logic & Interface validation
└── tests/                      # Pytest suite (24 tests)

frontend/
├── src/
│   ├── api/client.js           # Axios wrapper
│   ├── App.jsx                 # Main 3-col Dashboard View
│   └── App.css                 # CSS Variables & Layout styling
```

## Setup & Running Locally

1. **Backend:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python seed_db.py
   python app.py
   ```

2. **Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. **Running Tests:**
   ```bash
   cd backend
   pytest tests/ -v
   ```
