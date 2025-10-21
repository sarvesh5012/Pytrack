# PyTrack - Change Request & Impact Tracker (Python Flask)

A lightweight PLM-inspired Change Request and Impact Tracker implemented in Python using Flask and SQLite.
This project is intended as a demo for interview/project portfolio. It provides REST APIs for managing users,
components, change requests (CRs), impacts, and a simple analytics/visualization script.

## Features
- User registration and login (JWT-based)
- Create and manage Change Requests with statuses (Draft, Pending, Approved, Rejected)
- Track impacted components for each CR
- Simple dashboard endpoints and a visualization script that saves plots (matplotlib)
- SQLite database (db.sqlite3) for ease of setup
- Ready-to-run with virtualenv or Docker

## Quick start (local)
1. Create virtualenv and activate:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Initialize DB and run demo data script:
   ```bash
   python init_db.py
   python demo_data.py
   ```

4. Run the app:
   ```bash
   python app.py
   ```

5. The API will be available at `http://127.0.0.1:5000/`.

## Useful endpoints
- `POST /register` - register new user (json: username, password, role)
- `POST /login` - login (json: username, password) -> returns access token
- `POST /components` - create component (auth required)
- `GET /components` - list components
- `POST /crs` - create change request (auth required)
- `GET /crs` - list change requests
- `PUT /crs/<id>/status` - update status (auth required: manager/reviewer)
- `POST /crs/<id>/impacts` - add impacted component to CR
- `GET /dashboard/stats` - basic stats summary (auth required)

## Visualization
Run:
```bash
python visualize.py
```
This will create `reports/` directory with PNG charts showing CR counts by status and CRs over time.

## Notes
- This is a demo scaffold focused on Python, data models, and API design.
- For production, replace SQLite with PostgreSQL, add migrations, and secure secrets.

