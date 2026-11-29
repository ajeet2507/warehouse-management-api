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

## Production deployment

Install production dependencies and collect static assets:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

Start the WSGI application with Gunicorn:

```powershell
gunicorn config.wsgi:application --bind 0.0.0.0:$env:PORT --workers 2
```

For Unix hosting shells, the same bind command is:

```sh
gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2
```

Gunicorn is intended for Linux hosting. For local Windows verification,
Waitress may be used instead:

```powershell
waitress-serve --listen=127.0.0.1:8000 config.wsgi:application
```

Recommended production environment variables:

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Required secret key; generate a unique value |
| `DJANGO_DEBUG` | Set to `false` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated deployed hostnames |
| `DATABASE_URL` | PostgreSQL connection URL |
| `CORS_ALLOWED_ORIGINS` | Comma-separated frontend HTTPS origins |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated trusted HTTPS origins |
| `SECURE_SSL_REDIRECT` | Set to `true` behind HTTPS |
| `SECURE_HSTS_SECONDS` | Recommended value such as `31536000` |

WhiteNoise serves collected static files, including Django admin assets.
Do not set `DJANGO_SECRET_KEY`, database credentials, or JWT configuration values
in source control.
