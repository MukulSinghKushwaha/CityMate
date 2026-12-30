# CityMate

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.0+-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Database](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Django-based community platform that connects college students from the same hometown or district. CityMate helps students discover trusted peers, verify their identity, coordinate travel plans and help requests on a unified community board, build trust through peer endorsements, and message each other directly.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Key Routes](#key-routes)
- [Verification Notes](#verification-notes)
- [License](#license)

---

## Features

### Authentication & Profiles
- Standard user registration, login, and password management powered by Django Auth.
- Customizable profiles with hometown/district, college, academic year, bio, and profile photo (with deterministic [DiceBear](https://www.dicebear.com/) fallback avatars).
- Optional ID document uploads (hometown/Aadhaar ID and college ID) for manual review via Django Admin.

### Identity & Trust Verification
- **Aadhaar Verification** (`/verify-aadhaar/`): Simulated OTP verification flow for 12-digit Aadhaar numbers.
- **College Email Verification** (`/verify-college/`): OTP verification for official college email addresses ending in `.edu.in` or `.ac.in`.
- **Peer Endorsements & Trust Score**: Connected students can endorse each other once, incrementing the recipient's `trust_score`.

### Hometown Matching & Networking
- Automatic matching with students from the same hometown or district.
- Full connection workflow: send, accept, reject, and cancel requests.
- Search and discover students across the platform.

### Unified Community Board
- Create, browse, and delete posts categorized as:
  - **Help Requests** (`REQUEST`)
  - **Travel Plans** (`TRAVEL`) with optional travel dates
  - **Events / Meetups** (`EVENT`) with optional event timestamps
- Supports urgent flags for time-sensitive requests.

### Direct Messaging & Notifications
- One-to-one messaging between connected students.
- In-app notifications for connection requests, accepted connections, new messages, and travel plan updates.

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| **Backend** | Python, Django (`>=5.0.0`) |
| **Database** | SQLite (`db.sqlite3`) |
| **Frontend** | Django Templates (HTML, CSS) |
| **Media & Imaging** | Pillow (`>=10.0.0`) |
| **OCR Utility** | `pytesseract` (`>=0.3.10`) |
| **Configuration** | `python-dotenv` (`>=1.0.0`) |

---

## Project Structure

```text
CityMate/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── citymate/                  # Django project configuration
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── core/                      # Main application
    ├── admin.py
    ├── apps.py
    ├── forms.py
    ├── models.py
    ├── signals.py
    ├── tests.py
    ├── views.py
    ├── migrations/
    ├── static/
    │   └── css/
    └── templates/
```

---

## Getting Started

### Prerequisites

- Python `3.10+`
- `pip`
- (Optional) [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed locally if using `pytesseract` features

### 1. Clone the repository

```bash
git clone https://github.com/MukulSinghKushwaha/CityMate.git
cd CityMate
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and update the values:

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
cp .env.example .env
```

### 5. Apply migrations and run the development server

```bash
python manage.py migrate
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

### 6. (Optional) Create an admin user

```bash
python manage.py createsuperuser
```

Sign in to the Django Admin panel at [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/) to manage users, profiles, community posts, and manual ID verifications.

---

## Environment Variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `SECRET_KEY` | Yes (prod) | Insecure dev fallback | Django secret key for cryptographic signing. |
| `DEBUG` | No | `True` | Set to `False` in production. |
| `ALLOWED_HOSTS` | No | `*` | Comma-separated list of allowed hostnames. |
| `EMAIL_HOST_USER` | No | `""` | Gmail SMTP username for sending OTP emails. |
| `EMAIL_HOST_PASSWORD` | No | `""` | Gmail SMTP password / app password. |

> When `EMAIL_HOST_USER` is not set, Django automatically falls back to the console email backend, printing verification emails directly in your terminal.

---

## Key Routes

| Route | Description |
| --- | --- |
| `/` | Landing page |
| `/register/` | User registration |
| `/accounts/login/` | User login |
| `/dashboard/` | Authenticated user dashboard |
| `/profile/` & `/edit-profile/` | View and edit user profile |
| `/verify-aadhaar/` | Simulated Aadhaar OTP verification |
| `/verify-college/` | College email (`.edu.in` / `.ac.in`) OTP verification |
| `/matches/` | Students from the same hometown/district |
| `/search/` | Search students |
| `/incoming-requests/` | Pending incoming connection requests |
| `/outgoing-requests/` | Pending outgoing connection requests |
| `/my-connections/` | Accepted connections list |
| `/community/` | Unified community board (`REQUEST`, `TRAVEL`, `EVENT`) |
| `/community/create/` | Create a new community post |
| `/chat/<user_id>/` | Direct messaging with a connected student |
| `/notifications/` | In-app notifications |
| `/admin/` | Django Admin interface |

---

## Verification Notes

- **Aadhaar verification** is currently **simulated** for demonstration purposes and does not connect to UIDAI APIs.
- **College email verification** sends OTPs via Gmail SMTP when `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` are configured; otherwise, OTPs are logged to the development console.
- **Uploaded ID documents** (`media/`) are excluded from version control via `.gitignore` and can be reviewed manually in Django Admin.

---

## License

This project is licensed under the [MIT License](LICENSE) — © 2026 Mukul Singh Kushwaha.
