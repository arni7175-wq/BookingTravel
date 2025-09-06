# Module: templates/

This folder contains all HTML templates for the web application, using Jinja2 templating and Tailwind CSS for styling.

## Main Templates
- `base.html`: Base layout, includes Tailwind CSS and shared UI
- `index.html`: Home page
- `login.html`: Login form
- `signup.html`: Signup form
- `dashboard.html`: User dashboard, shows bookings, bills, logs
- `book_transport.html`: Booking form (dynamic, with dropdowns for state/city, operator, bus name)
- `booking_list.html`: List of all bookings, with edit/cancel actions and status display
- `edit_booking.html`: Edit booking form, handles price change, refund, and extra payment
- `payment.html`: Payment form for bookings
- `ticket.html`: (if present) Shows ticket details

## Usage
- Templates are rendered by Flask routes in `app.py`
- Use Jinja2 syntax for dynamic content
- Tailwind CSS is used for all styling
- JavaScript is used for dynamic dropdowns and form logic
