# Deployment Guide

## Local development

1. Create a Supabase project.
2. Copy the Supabase PostgreSQL connection string.
3. Create `.env` from `.env.example`.
4. Set `DATABASE_URL`, `SECRET_KEY`, `UPLOAD_FOLDER`, and `PDF_FOLDER`.

```powershell
cd "C:\Users\ASUS\OneDrive\Documents\New project\project"
python -m pip install -r requirements.txt
flask --app app:app init-db
flask --app app:app seed
python app.py
```

Open `http://127.0.0.1:5000`.

## Production on Render

1. Push this project to GitHub.
2. Create a new Render Web Service or Blueprint.
3. Connect this repository.
4. Add environment variables:
   - `SECRET_KEY`
   - `DATABASE_URL` from Supabase
   - `DEFAULT_ADMIN_EMAIL`
   - `DEFAULT_ADMIN_PASSWORD`
   - `DEFAULT_DEALER_EMAIL`
   - `DEFAULT_DEALER_PASSWORD`
   - `FLASK_DEBUG=0`
   - `SESSION_COOKIE_SECURE=1`
   - `AUTO_CREATE_TABLES=1`
   - `UPLOAD_FOLDER=/opt/render/project/src/static/uploads/cars`
   - `PDF_FOLDER=/opt/render/project/src/static/pdfs`
5. Render can use either:
   - `Procfile`: `web: gunicorn --workers 2 --threads 4 --timeout 120 app:app`
   - `render.yaml`: build and start commands
   - `runtime.txt`: pins the Python runtime
6. After first deploy, open the Render shell and run:

```bash
flask --app app:app init-db
flask --app app:app seed
```

## Environment variables

Use `.env.example` as the reference.

Important values:

- `SECRET_KEY`: required for session security.
- `DATABASE_URL`: Supabase PostgreSQL connection string.
- `DEFAULT_ADMIN_PASSWORD`: required to create the first admin account during seeding.
- `DEFAULT_DEALER_PASSWORD`: optional dealer seed account password.
- `SESSION_COOKIE_SECURE`: set to `1` on Render because production traffic uses HTTPS.
- `UPLOAD_FOLDER`: image storage path.
- `PDF_FOLDER`: invoice PDF storage path.
- `FLASK_DEBUG`: must be `0` in production.

## Static and uploaded files

Uploaded images are stored in `static/uploads/cars`. Generated invoice PDFs are stored in `static/pdfs`. For a larger production system, connect this layer to S3, Cloudinary, or Render persistent disk.

## Supabase notes

Use the pooled Supabase connection string for Render when possible and append `?sslmode=require` if Supabase requires SSL. If the database password contains symbols such as `@`, `#`, `%`, or `/`, URL encode the password before saving `DATABASE_URL`.
