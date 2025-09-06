# Daily Travel Booking System - Main Documentation

## Overview
A modern web application for daily bus travel booking, built with Python, Flask, and Tailwind CSS. Features include user authentication, dynamic booking forms, payment/refund logic, and a responsive UI.

## Features
- User registration and login
- Dashboard with booking, billing, and travel logs
- Book transport with dynamic state/city, operator, and bus name dropdowns
- Auto-calculated seats and price
- Edit bookings (with refund or extra payment logic)
- Cancel bookings
- Payment integration (with validation)
- Booking list with search, filter, pagination, and status display
- Context-aware navigation and session persistence
- Modern UI with Tailwind CSS and bus-themed backgrounds

## Technologies Used
- Python 3.13
- Flask (web framework)
- Flask-SQLAlchemy (ORM)
- SQLite (database)
- Jinja2 (templating)
- Tailwind CSS (frontend styling)
- JavaScript (dynamic form logic)

## How to Run
1. (Recommended) Create a virtual environment:
	- Windows: `python -m venv .venv`
	- macOS/Linux: `python3 -m venv .venv`
2. Activate the virtual environment:
	- Windows: `.venv\Scripts\activate`
	- macOS/Linux: `source .venv/bin/activate`
3. Install dependencies:
	- `pip install -r requirements.txt`
4. Run the application:
	- `python app.py`
5. Access the app at http://127.0.0.1:5000/

## Folder Structure
- `app.py` : Main backend logic
- `templates/` : All HTML templates
- `static/` : (Optional) Static assets
- `database/` : SQLite DB file
- `docs/` : Documentation

## Notes
- All business logic is in `app.py`
- UI is fully responsive and modern
- All forms have server-side validation
- Payment and refund flows are handled during booking edit
- See module docs in `docs/` for more details
