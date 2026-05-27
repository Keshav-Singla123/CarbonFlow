# Breathe ESG Ingestor

Carbon emissions activity data ingestion and review platform built with Django REST Framework and React.

## Features

- Upload SAP, utility Green Button, and corporate travel CSV files.
- Parse source rows into normalized `EmissionRecord` objects.
- Preserve original rows in `raw_data` for audit review.
- Flag suspicious rows without failing the whole batch.
- Approve or manually flag records with audit logs.
- Dashboard, upload preview, review filters, and batch detail views.

## Backend Setup

```bash
cd backend
py -3.14 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py runserver
```

The API runs at `http://localhost:8000/api`.

The backend is pinned for Python 3.14 compatibility with Django 5.2.x and `psycopg[binary]`. This avoids the Windows source-build failure caused by older `psycopg2-binary` wheels.

## Frontend Setup

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

The React app runs at `http://localhost:5173`.

## API Endpoints

- `POST /api/ingest/sap/`
- `POST /api/ingest/utility/`
- `POST /api/ingest/travel/`
- `GET /api/records/?status=&source=&scope=`
- `PATCH /api/records/:id/approve/`
- `PATCH /api/records/:id/flag/`
- `GET /api/batches/`
- `GET /api/batches/:id/`
- `GET /api/dashboard/stats/`

## Sample Data

Use these files for upload testing:

- `backend/sample_data/sap_sample.csv`
- `backend/sample_data/utility_sample.csv`
- `backend/sample_data/travel_sample.csv`

## Render Backend Deployment

Deploy the `backend` directory as a Render Web Service.

Recommended Render settings:

- Root Directory: `backend`
- Runtime: `Python 3`
- Build Command: `pip install -r requirements.txt`
- Start Command: `python manage.py migrate --noinput && gunicorn breatheesg.wsgi --log-file -`

Set environment variables:

- `SECRET_KEY`
- `DEBUG=False`
- `ALLOWED_HOSTS`
- `CORS_ALLOWED_ORIGINS`

For the current deployment:

```env
ALLOWED_HOSTS=carbonflow-backend-28cq.onrender.com
CORS_ALLOWED_ORIGINS=https://carbon-flow-chi.vercel.app
```

If a managed Postgres database is added, also set:

```env
DATABASE_URL=your-render-postgres-database-url
```

## Vercel Frontend Deployment

Deploy the `frontend` directory as the Vercel project root.

Set:

```bash
VITE_API_BASE_URL=https://carbonflow-backend-28cq.onrender.com/api
```
