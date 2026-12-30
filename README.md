# CityMate

CityMate is a Django-based web platform that connects college students from the same hometown/district. Students can discover peers, verify their identity, post on a unified community board (help requests, travel plans, events/meetups), endorse each other to build a trust score, and chat directly.

## Features

- **Authentication & Profiles**
  - User registration, login, and password management via Django Auth.
  - Editable profiles with hometown, college, academic year, bio, and profile picture (with DiceBear fallback avatars).
  - **Verification:** Simulated OTP verification for Aadhaar (`verify-aadhaar/`) and official college emails ending in `.edu.in` or `.ac.in` (`verify-college/`), plus ID document uploads for admin verification.
- **Hometown Matching & Connections**
  - Match with students from the same hometown/district (`matches/`).
  - Send, accept, reject, and cancel connection requests (`incoming-requests/`, `outgoing-requests/`, `my-connections/`).
  - Peer endorsements that contribute to a user's `trust_score`.
- **Search**
  - Search and discover other students (`search/`).
- **Unified Community Board**
  - Create, view, and delete posts categorized as **Help Requests** (`REQUEST`), **Travel Plans** (`TRAVEL`), and **Events / Meetups** (`EVENT`), with urgent flags and optional event/travel dates (`community/`).
- **Direct Messaging & Notifications**
  - One-to-one chat between connected students (`chat/<user_id>/`).
  - In-app notifications for connection requests, acceptances, new messages, and travel plan updates (`notifications/`).

## Tech Stack

- **Backend:** Python, Django (`>=5.0.0`)
- **Database:** SQLite (`db.sqlite3`)
- **Libraries:** `Pillow`, `python-dotenv`, `pytesseract`
- **Frontend:** Django Templates (HTML/CSS)

## Project Structure

```text
CityMate/
├── README.md
└── Citymate/
    ├── manage.py
    ├── requirements.txt
    ├── .env.example
    ├── db.sqlite3
    ├── citymate/          # Django project settings & root URLs
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py / asgi.py
    └── core/              # Main application
        ├── models.py
        ├── views.py
        ├── forms.py
        ├── admin.py
        ├── migrations/
        └── templates/
```

## Getting Started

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
pip install -r Citymate/requirements.txt
```

### 4. Configure environment variables

Copy `Citymate/.env.example` to `Citymate/.env` and update the values as needed:

```env
SECRET_KEY=your-production-secret-key-goes-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 5. Run migrations and start the server

```bash
cd Citymate
python manage.py migrate
python manage.py runserver
```

The app will be available at `http://127.0.0.1:8000/`.

### 6. (Optional) Create an admin user

```bash
python manage.py createsuperuser
```

Access the Django admin panel at `http://127.0.0.1:8000/admin/` to manage users, profiles, and ID verifications.

## License

This project is currently unlicensed. Add a license if you plan to distribute it publicly.
