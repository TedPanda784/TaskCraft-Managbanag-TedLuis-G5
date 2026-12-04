# TaskCraft

TaskCraft is a lightweight Django and PostgreSQL sprint and bug manager for
indie game developers and students building solo or small game projects. It
organizes work around game-development logic rather than general-purpose task
management.

## Links

- Deployment: https://taskcraft-managbanag-tedluis-g5.onrender.com
- GitHub: https://github.com/TedPanda784/TaskCraft-Managbanag-TedLuis-G5

## Features

- Private developer accounts with registration, login, logout, and profiles.
- Role-based student and admin dashboards; the admin member overview is
  restricted to admin-role accounts and superusers.
- Project creation and management.
- A four-track sprint board: Game Loop, UI/UX, State Logic, and Active Bugs.
- Task search and filtering by logic track and status.
- Milestone management and a project progress report.
- Bug reports with priority, error logs, and ordered reproduction steps.
- Owner-scoped project data; one account cannot view or change another
  developer's projects.

The application data model has seven related tables: users, projects, logic
tracks, tasks, milestones, bug details, and reproduction steps. The logic-track
table is populated with the four built-in tracks by a data migration.

## Local setup

1. Install Python and create a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env`. Set a private Django secret key and your
   PostgreSQL connection values. For Supabase, use the direct or session pooler
   connection details from the Supabase dashboard and set `DB_SSLMODE=require`.
   Set `DJANGO_DEBUG=True` for local development. Never commit `.env`.

3. Apply migrations and create an account:

   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

4. Start the development server and open `http://127.0.0.1:8080/`:

   ```powershell
   python manage.py runserver 127.0.0.1:8080
   ```

Admin-role accounts can open the account overview at
`http://127.0.0.1:8080/admin-panel/`. The Django administration site remains at
`http://127.0.0.1:8080/admin/` and requires staff permissions.

Run the full Django test suite with:

```powershell
python manage.py test
```

Tests use an isolated in-memory SQLite database by default and do not touch the
configured PostgreSQL service. To explicitly run tests against PostgreSQL, set
`USE_SQLITE_FOR_TESTS=False` in the environment.

## Production deployment (Render + Supabase)

The production service uses hosted PostgreSQL; do not use the local SQLite
database for deployment.

1. Create a Supabase project and copy its PostgreSQL connection URI. Use the
   session pooler or direct connection (not the transaction pooler) if available.
2. In Render, create a **Web Service** from this public repository and select
   the `main` branch. Set the build command to:

   ```text
   pip install -r requirements.txt && python manage.py collectstatic --no-input
   ```

   Set the start command to:

   ```text
   python manage.py migrate --no-input && python manage.py seed_demo_data && gunicorn campusconnect.wsgi:application --bind 0.0.0.0:$PORT
   ```

3. Configure these environment variables in Render. Generate a unique,
   private `DJANGO_SECRET_KEY`; enter passwords only in the hosting dashboard:

   | Variable | Value |
   | --- | --- |
   | `DJANGO_DEBUG` | `False` |
   | `DJANGO_SECRET_KEY` | Generated private secret |
   | `DJANGO_SECURE_SSL_REDIRECT` | `True` |
   | `DJANGO_ALLOWED_HOSTS` | Render hostname (e.g. `taskcraft.onrender.com`) |
   | `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://` followed by the Render hostname |
   | `DATABASE_URL` | Supabase PostgreSQL connection URI |
   | `TASKCRAFT_DEMO_STUDENT_USERNAME` | Test student username |
   | `TASKCRAFT_DEMO_STUDENT_PASSWORD` | Unique test-only password |
   | `TASKCRAFT_DEMO_ADMIN_USERNAME` | Test admin-role username |
   | `TASKCRAFT_DEMO_ADMIN_PASSWORD` | Unique test-only password |

   Render automatically supplies its service hostname; the app adds it to
   `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`. Add any custom domain to both
   variables as well. The startup command applies database migrations; static
   assets are collected during the build and served with WhiteNoise over HTTPS.
4. Open the Render service URL, register or use the seeded role accounts, and
   verify login, project/task/bug flows, static assets, and an invalid URL. Keep
   the Render service and Supabase project active until grading is complete.

### Test accounts

The startup seed command creates a student and an admin-role account plus demo
project/sprint/bug data. It requires the four `TASKCRAFT_DEMO_*` environment
variables above. Existing demo-account passwords are synchronized from those
environment variables at startup, so changing them in Render and redeploying
rotates the corresponding passwords. The seed credentials are test-only and
must not be reused for any personal account:

- Student: username `student`; password `123student`
- Admin role: username `admin`; password `superadmin`

## Data ownership and bug logging

Projects belong to their creator. Tasks and milestones are attached to a
project; bug details belong to an Active Bugs task and require a priority, an
error log, and at least one reproduction step. Deleting a project removes its
tasks, milestones, and associated bug reports.
