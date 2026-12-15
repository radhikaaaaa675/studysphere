# StudySphere
Smart Student Planning and Performance Management System (Django + SQLite + Bootstrap 5 + Chart.js)

## Run
    python -m venv venv
    venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
    pip install -r requirements.txt
    python manage.py makemigrations core
    python manage.py migrate
    python manage.py runserver
Open http://127.0.0.1:8000, register, add a subject, then add sessions and marks.
Internet is needed for Bootstrap, Chart.js and the font.

## Modules
Accounts, subjects, study planner and calendar, marks, analytics, recommendations, study streak.

## Recommendation rules (average %)
Below 50: High. 50 to below 65: Medium. 65 to below 80: Low. 80 and above: On track.

## Tables
User, Subject, StudySession, Mark, StudyActivity. Every record belongs to one user.
