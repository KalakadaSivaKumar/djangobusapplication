# Smart Online Booking — Django Edition

This project has been migrated from Flask to **Django**. Flask, Flask-Login, Flask-SQLAlchemy and Flask blueprints are not used. Django views, URL routing, authentication/session middleware, Django ORM and SQLite are used instead. The original HTML/CSS UI and Random Forest demand-prediction logic are retained and adapted.

## Requirements
- Python 3.10+
- Internet connection for installing Python packages

## Windows setup (PowerShell)
```powershell
cd Smart_Online_Booking_Django
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python scripts\seed.py
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Demo accounts
- User: `demo@busbooking.com` / `demo123`
- Admin: `admin@busbooking.com` / `admin123`

Admin dashboard: log in with the admin account, then open `/admin/dashboard/`.

## Features
- Bus search by route and date
- Registration/login using Django authentication and hashed passwords
- Seat selection and passenger details, with booked-seat validation
- Booking confirmation and downloadable PDF tickets
- My Bookings and protected admin dashboard/add-bus form
- Random Forest demand prediction JSON endpoint
- SQLite database managed through Django ORM

ML endpoint example:
`http://127.0.0.1:8000/ml/predict/?month=9&weekday=5&departure_hour=20&price=899&rating=4.5&days_before=3`

## Important
- Run `python manage.py migrate` before running the seed script.
- `python scripts/seed.py` resets the demo bus/schedule data and recreates the two demo users. Do not run it on a database whose demo data/bookings you want to preserve.
- Set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, and `DJANGO_ALLOWED_HOSTS` before production deployment.
