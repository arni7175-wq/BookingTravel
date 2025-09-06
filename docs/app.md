# Module: app.py

This is the main Flask application file for the Daily Travel Booking System. It contains all backend logic, including models, routes, validation, and session management.

## Key Features
- User authentication (signup, login, session)
- Booking creation, editing, cancellation
- Payment and refund handling
- Dynamic forms (state/city, bus operator, bus name)
- Server-side validation
- Dashboard and booking list views

## Usage
- Run the app: `python app.py`
- The app will start on http://127.0.0.1:5000/
- All routes are defined in this file. See below for main endpoints:

### Main Endpoints
- `/` : Home page
- `/login` : User login
- `/signup` : User registration
- `/dashboard/<user_id>` : User dashboard
- `/book_transport/<user_id>` : Book a new trip
- `/booking_list` : View all bookings
- `/edit_booking/<booking_id>` : Edit a booking (with payment/refund logic)
- `/cancel_booking/<booking_id>` : Cancel a booking
- `/payment/<booking_id>` : Make a payment for a booking

## Models
- `User`: Stores user info
- `TravelBooking`: Stores booking info
- `PaymentDetails`: Stores payment info
- `Bill`: Stores billing info
- `TravelLog`: Stores travel logs

## Notes
- All business logic and validation is handled in this file.
- Uses Flask-SQLAlchemy for ORM and SQLite for storage.
- See templates for frontend details.
