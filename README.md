# CarHub Pro

Production-ready Second-Hand Car Buying & Selling Management System.

CarHub Pro is designed as a real dealer CRM + marketplace operations platform for showrooms, dealers, buyers, and sellers.

## Features

- Role-based authentication for admin, dealer, and customer accounts
- Customer profiles with buyer, seller, and dual-role classification
- Car inventory with dealer ownership, seller mapping, status tracking, and multiple image upload
- Smart search and filters by brand, fuel type, city, status, price, and keyword
- Transaction workflow with payment status, inventory status updates, printable invoices, and stored PDF invoices
- Dashboard analytics with revenue, status counts, inventory mix, and activity trail
- Notifications and audit activity models
- REST API endpoints under `/api/v1`
- PostgreSQL-only persistence through Supabase or any managed PostgreSQL provider
- Render deployment blueprint
- Responsive SaaS dashboard UI with dark mode and modal forms

## Folder Structure

```text
project/
  app.py
  carhub/
    __init__.py
    config.py
    extensions.py
    models.py
    security.py
    utils.py
    blueprints/
      api.py
      auth.py
      customers.py
      dashboard.py
      errors.py
      exports.py
      inventory.py
      transactions.py
  templates/
    auth/
    customers/
    dashboard/
    errors/
    inventory/
    transactions/
    base.html
  static/
    css/carhub.css
    js/carhub.js
    uploads/cars/
    pdfs/
  docs/
    DATABASE_SCHEMA.md
  DEPLOYMENT.md
  Procfile
  render.yaml
  runtime.txt
  requirements.txt
  .env.example
```

## Local Setup

Create a `.env` file from `.env.example` and add your Supabase PostgreSQL connection string.

```powershell
cd "C:\Users\ASUS\OneDrive\Documents\New project\project"
python -m pip install -r requirements.txt
flask --app app:app init-db
flask --app app:app seed
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Initial Accounts

```text
Admin and dealer accounts are created from:

DEFAULT_ADMIN_EMAIL
DEFAULT_ADMIN_PASSWORD
DEFAULT_DEALER_EMAIL
DEFAULT_DEALER_PASSWORD
```

Set strong values in `.env` locally and in Render environment variables before first deploy. The login screen only shows these credentials when `FLASK_DEBUG=1`.

## PostgreSQL Configuration

For production, set:

```text
DATABASE_URL=postgresql://USER:PASSWORD@HOST:PORT/DATABASE
SECRET_KEY=your-secure-secret
FLASK_DEBUG=0
```

The application requires PostgreSQL. `DATABASE_URL` must point to Supabase or another managed PostgreSQL database.

Use `?sslmode=require` on Supabase URLs when your connection string requires SSL. If your password contains special characters, URL encode the password before adding it to `.env` or Render.

## REST API

Authenticated endpoints:

```text
GET /api/v1/health
GET /api/v1/cars
GET /api/v1/customers
GET /api/v1/transactions
```

## Sample Data

Sample users, customers, and cars are created automatically on first run. You can also run:

```powershell
flask --app app:app seed
```

## PDF Invoices and Exports

Completed transactions generate invoices automatically under `static/pdfs/` and store the relative PDF path in the `transactions` table. The transactions screen includes Generate PDF and Download PDF actions, plus CSV export routes for customers, cars, and transactions.

## Deployment

Use [DEPLOYMENT.md](DEPLOYMENT.md) for Render deployment steps. The repository includes `render.yaml` and `Procfile` for deployment.
