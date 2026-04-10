# PlumbBros

A web application for plumbing company staff to manage customer accounts, schedule service appointments, request supplies, and view service history.

**Tech stack:** Python · Flask · SQLite · Bootstrap 5 · jQuery

---

## Project Structure

```
plumb-bros/
├── app/
│   ├── __init__.py          # App factory — creates and configures the Flask app
│   ├── database.py          # Database connection helpers and CLI commands
│   ├── decorators.py        # @login_required decorator
│   ├── schema.sql           # SQL table definitions
│   ├── routes/
│   │   ├── auth.py          # Login / logout
│   │   ├── customers.py     # Create, search, update customers
│   │   ├── appointments.py  # Book and cancel appointments
│   │   └── supplies.py      # Request supplies
│   ├── static/
│   │   ├── css/style.css    # Custom styles (on top of Bootstrap)
│   │   ├── js/              # One JS file per feature
│   │   ├── images/          # Background image and icons
│   │   └── vendor/          # Bootstrap + jQuery (local, no CDN needed)
│   └── templates/
│       ├── base.html        # Shared page layout
│       ├── auth/
│       ├── customers/
│       ├── appointments/
│       └── supplies/
├── instance/                # SQLite database lives here (gitignored)
├── tests/                   # Automated tests
├── run.py                   # Start the development server
├── requirements.txt         # Python dependencies
├── download_vendor.py       # Downloads Bootstrap + jQuery locally
├── .env.example             # Template for your .env file
└── .gitignore
```

---

## Setup Instructions

### 1. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Mac / Linux
venv\Scripts\activate           # Windows
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create your `.env` file

```bash
cp .env.example .env
```

Open `.env` and set a real `SECRET_KEY`. Generate one with:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 4. Download Bootstrap and jQuery

```bash
python download_vendor.py
```

This saves Bootstrap and jQuery to `app/static/vendor/` so the app works without an internet connection.

### 5. Set up the database

```bash
flask --app run init-db
flask --app run seed-db
```

`init-db` creates the tables. `seed-db` creates a test plumber account you can log in with immediately.

### 6. Run the app

```bash
python run.py
```

Visit **http://localhost:5000** in your browser.

---

## Test Login Credentials

After running `flask seed-db`:

| Field        | Value           |
|-------------|-----------------|
| First Name  | Test            |
| Last Name   | Plumber         |
| Plumber ID  | 1234            |
| Password    | Admin@1         |
| Phone       | 555-123-4567    |

---

## Features

| Transaction       | What it does                                               |
|------------------|------------------------------------------------------------|
| Search Account   | View the plumber's full service history in a table         |
| Book Appointment | Verify a customer exists, then schedule a service          |
| Cancel Appointment | Look up an appointment by ID and delete it               |
| Request Supplies | Log supplies needed for a specific service appointment     |
| Update Customer  | Edit a customer's address, phone, or name                  |
| Create Account   | Add a new customer to the system                           |

---

## Running Tests

```bash
pytest
```

For more detail:
```bash
pytest -v
```

For a coverage report:
```bash
pip install pytest-cov
pytest --cov=app
```

---

## Security Features

- **Password hashing** — Passwords are hashed with `werkzeug.security` before being stored. Plaintext passwords are never saved to the database.
- **CSRF protection** — All forms include a CSRF token (via Flask-WTF) to prevent cross-site request forgery attacks.
- **Session-based auth** — A `@login_required` decorator protects all routes that require a logged-in plumber.
- **Environment variables** — The secret key and other sensitive config live in `.env`, which is never committed to Git.
- **Parameterized queries** — All database queries use `?` placeholders, preventing SQL injection.

---

## Database Schema

```
plumbers         — Staff accounts (hashed passwords)
customers        — Customer contact and address info
service_records  — Appointments (linked to a plumber and customer)
supplies_records — Supplies needed for a specific appointment
```
