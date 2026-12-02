# Personal Task Management System

A Django web application for creating and organizing personal tasks. Users register and sign in, then manage their own task list through a personalized dashboard.

## Features

- User registration, login, logout, profile management, and password changes.
- Personalized dashboard with task totals, progress counts, overdue count, and recently updated tasks.
- Complete task CRUD: create, view, update, and delete personal tasks.
- Search tasks by title or description.
- Filter tasks by status.
- Set task priority to Low, Medium, or High.
- Set task status to To do, In progress, or Done.
- Optionally add a due date and description.
- Authorization ensures a user can only view or change their own tasks.

This project is task-only. It does not include employee or department management or task assignment to other users.

## Technology

- Python (tested with Python 3.14)
- Django 6.1.3
- SQLite
- Django templates, HTML, CSS, JavaScript, Bootstrap 5, and Bootstrap Icons
- Pillow for profile picture handling
- python-decouple for optional environment configuration

## Project layout

```text
TaskManagement/
├── manage.py
├── requirements.txt
├── db.sqlite3               # Local SQLite database
├── config/                   # Django settings and root URLs
├── accounts/                 # Registration, login, profile, dashboard
├── tasks/                    # Task model, CRUD views, and tests
├── templates/
│   ├── accounts/
│   ├── dashboard/
│   └── tasks/
├── static/                   # CSS and JavaScript
└── media/                    # Uploaded profile pictures
```

## Setup on Windows

Open PowerShell in the project directory:

```powershell
cd C:\Users\Ronak\OneDrive\Desktop\TaskManagement
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
```

If Python 3.14 is not installed, create the virtual environment with another Python version supported by the pinned Django release.

Start the development server:

```powershell
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in a browser. Stop the server with `Ctrl+C`.

## First use

1. Select **Register** on the sign-in page and create an account.
2. Sign in with the account.
3. Use **Dashboard** to review your task counts and recent activity.
4. Open **Tasks** to create, search, filter, edit, or delete your tasks.

## Main URLs

| URL | Purpose | Access |
|---|---|---|
| `/` | Sign-in page | Public |
| `/register/` | Create an account | Public while signed out |
| `/logout/` | Sign out | Signed-in user |
| `/dashboard/` | Personalized task dashboard | Signed-in user |
| `/profile/` | View account profile | Signed-in user |
| `/profile/update/` | Update profile | Signed-in user |
| `/profile/change-password/` | Change password | Signed-in user |
| `/tasks/` | List, search, and filter your tasks | Signed-in user |
| `/tasks/create/` | Create a task | Signed-in user |
| `/tasks/<id>/edit/` | Edit your task | Task owner |
| `/tasks/<id>/delete/` | Confirm and delete your task | Task owner |
| `/admin/` | Django administration site | Django staff/superuser |

## Data model

### Profile

One-to-one extension of the Django user account. Stores optional phone, address, and profile picture information.

### Task

Each task belongs to one user and stores:

- Title and optional description
- Status and priority
- Optional due date
- Creation and last-updated timestamps

Task ownership is enforced in the views as well as the interface. Supplying another task's ID does not grant access to it.

## Tests and checks

Run the automated test suite and Django system check:

```powershell
python manage.py test
python manage.py check
```

The tests cover registration and login, dashboard personalization, task CRUD, search and status filtering, authentication requirements, and owner-only authorization.

## Configuration and deployment notes

- The current settings use SQLite at `db.sqlite3`. PostgreSQL or `DATABASE_URL` configuration is not implemented.
- `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` can be provided through a root `.env` file using `python-decouple`.
- The development fallback secret and demo credentials are not suitable for production.
- Before production use, configure a production database, secure secret management, HTTPS, static/media hosting, and production-grade server settings.
