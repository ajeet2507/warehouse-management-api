# Warehouse Management API

Django REST Framework backend for the Warehouse Management System.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Copy `.env.example` to your local environment and provide deployment-specific values.

## Tests

```powershell
python manage.py check
python manage.py test
```

For production, set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL`,
`CORS_ALLOWED_ORIGINS`, and HTTPS settings. Use PostgreSQL through `DATABASE_URL`
for persistent hosted database storage.
