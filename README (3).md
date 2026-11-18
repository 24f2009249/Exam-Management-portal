# Examination Management Portal (MAD-2)

A web-based examination management system developed using Flask, Vue.js,
Bootstrap, SQLite, Redis, and Celery.

## Features

-   **Admin:** Manage courses, examinations, examiners, assignments,
    bookings, evaluations, and result publication.
-   **Examiner:** View assigned examinations, create slots, manage
    bookings, and submit student evaluations.
-   **Student:** Register, log in, book examination slots, receive
    notifications, and view published results.
-   **Background tasks:** Celery handles scheduled reminders, reports,
    and CSV exports. Redis is used for caching and as the Celery broker.

## Requirements

-   Python 3.10+
-   Node.js and npm
-   Docker Desktop
-   Redis

## Run the Application

Start Redis:

``` powershell
docker start examportal-redis
docker exec -it examportal-redis redis-cli PING
```

Expected Redis response: `PONG`.

Start the Flask backend in a terminal:

``` powershell
cd backend
pip install -r requirements.txt
python app.py
```

Backend: `http://localhost:5000`

Start the Vue frontend in another terminal:

``` powershell
cd frontend
npm install
npm run serve
```

Frontend: `http://localhost:8080`

Start the Celery worker in another terminal:

``` powershell
cd backend
celery -A celery_config.celery worker --pool=solo --loglevel=info
```

Start Celery Beat in a separate terminal:

``` powershell
cd backend
celery -A celery_config.celery beat --loglevel=info
```

Keep Redis, Flask, Vue, the Celery worker, and Celery Beat running while
using the application.

## Configuration

Create a private `backend/.env` file using `.env.example` as a guide.
Add the environment variables required by the application, including
Redis and email settings. Do not include real passwords, email app
passwords, or secret keys in the submitted ZIP.

## Examination Workflow

1.  Admin creates an examination and assigns an approved examiner.
2.  Examiner creates examination slots during the slot-creation period.
3.  Admin opens student booking.
4.  Student books an available slot.
5.  Examiner submits the evaluation.
6.  Admin completes the examination and publishes results.
7.  Student views the published result and notifications.

The application enforces the configured slot-creation and booking time
windows. For a demonstration, use an examination whose configured time
window includes the current time.

## Database

SQLite tables are initialized programmatically by the backend. Do not
create tables manually. Include the generated database file only if
permitted or required by the submission instructions.

## Submission Notes

Include the backend and frontend source code, `requirements.txt`,
`package.json`, `package-lock.json`, `.env.example`, and this README.
Exclude `.env`, virtual environments, `node_modules`, `__pycache__`, and
other generated cache files.
