# Financial Ledger — Production-Ready Web App

A production-ready financial ledger application with users, currencies, authentication, admin panel, activity logging, and PostgreSQL support. Deployable on Render.

## Features

- **Users & Authentication**: Login, register, logout, role-based access (admin/user)
- **Currencies**: KES, USD with admin-managed currency list
- **Ledger**: Income/expense entries, payment methods (Cash, M-Pesa, Bank, Other)
- **Admin Panel**: User management, audit log, fund transfers, PDF/CSV export
- **Activity Logging**: AuditLog tracks all admin actions
- **PostgreSQL**: Production database via `DATABASE_URL`
- **SQLite**: Local development fallback
- **Automatic seeding**: Default admin (admin/admin123) and currencies (KES, USD) on first run

## Project Structure

```
├── app/
│   ├── __init__.py      # create_app() factory
│   ├── models.py        # User, Currency, LedgerEntry, AuditLog
│   ├── routes/
│   │   ├── auth.py
│   │   ├── main.py
│   │   ├── ledger.py
│   │   ├── admin.py
│   │   └── settings.py
│   ├── templates/
│   └── static/
│       ├── css/
│       └── js/
├── wsgi.py
├── config.py
├── run_app.py
├── Procfile
├── requirements.txt
├── .env.example
└── README.md
```

## Local Development

```bash
cp .env.example .env
# Edit .env: FLASK_ENV=development

pip install -r requirements.txt
python run_app.py
```

Or: `export FLASK_ENV=development && flask run`

**Login**: admin / admin123

## Deploy on Render

1. Push to GitHub
2. Create a **Web Service** on Render; connect your repo
3. Add a **PostgreSQL** database; link it (Render sets `DATABASE_URL`)
4. Set environment variables:
   - `SECRET_KEY` (generate a strong random value)
5. Deploy — Render uses `gunicorn wsgi:app` from Procfile

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Required in production |
| `DATABASE_URL` | PostgreSQL URL (Render sets automatically) |
| `DEV_DATABASE_URL` | SQLite for local dev (default: sqlite:///ledger.db) |
| `FLASK_ENV` | `development` or `production` |

## Default Admin

- **Username**: admin
- **Password**: admin123
