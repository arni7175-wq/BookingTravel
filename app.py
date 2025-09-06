from flask import session
from twilio.rest import Client

import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)

# Twilio configuration (replace with your credentials)
TWILIO_ACCOUNT_SID = 'AC115527e9da6217c382c5064c6c536f8a'
TWILIO_AUTH_TOKEN = 'b1f0363cba222b0fb31e6f308d7df3f8'
TWILIO_PHONE_NUMBER = '+15512108378'  # Your Twilio phone number

def send_sms(to_number, message):
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        client.messages.create(
            body=message,
            from_=TWILIO_PHONE_NUMBER,
            to=to_number
        )
        return True
    except Exception as e:
        print(f"Twilio SMS error: {e}")
        return False
base_dir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(base_dir, 'database', 'travel_booking.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SECRET_KEY'] = 'your_secret_key'
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False, unique=True)
    password = db.Column(db.String(200), nullable=False)
    payments = db.relationship('PaymentDetails', backref='user', lazy=True)
# PaymentDetails Model
from datetime import datetime

class PaymentDetails(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False)

class TravelBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(20), nullable=False)  # Travel date
    booking_date = db.Column(db.String(20), nullable=False, default='')  # Booking creation date
    destination = db.Column(db.String(100), nullable=False)
    travel_class = db.Column(db.String(50), nullable=False)
    adults = db.Column(db.Integer, nullable=False)
    children = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(50), nullable=False)
    bus_name = db.Column(db.String(100), nullable=True)
    provider = db.Column(db.String(100), nullable=True)
    client = db.Column(db.String(100), nullable=True)
    seats = db.Column(db.Integer, nullable=True)
    price = db.Column(db.Float, nullable=True)
    currency = db.Column(db.String(10), nullable=True)
    phone_number = db.Column(db.String(15), nullable=True)  # Added for booking-specific phone
from datetime import datetime

# Booking List Route
from datetime import datetime, timedelta
@app.route('/booking_list')
def booking_list():
    user_id = request.args.get('user_id') or session.get('user_id')
    if user_id:
        bookings_query = TravelBooking.query.filter_by(user_id=user_id)
    else:
        bookings_query = TravelBooking.query
    client = request.args.get('client')
    provider = request.args.get('provider')
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')
    page = int(request.args.get('page', 1))
    per_page = 10
    if client:
        bookings_query = bookings_query.filter(TravelBooking.client.ilike(f"%{client}%"))
    if provider:
        bookings_query = bookings_query.filter(TravelBooking.provider.ilike(f"%{provider}%"))
    if date_from:
        bookings_query = bookings_query.filter(TravelBooking.date >= date_from)
    if date_to:
        bookings_query = bookings_query.filter(TravelBooking.date <= date_to)
    bookings_paginated = bookings_query.order_by(TravelBooking.id.desc()).paginate(page=page, per_page=per_page, error_out=False)
    bookings = bookings_paginated.items
    # Add can_edit property to each booking
    now = datetime.now()
    for b in bookings:
        try:
            travel_dt = datetime.strptime(b.date, '%Y-%m-%d')
            b.can_edit = (travel_dt - now) > timedelta(hours=24)
        except Exception:
            b.can_edit = False
    total_count = bookings_paginated.total
    total_pages = bookings_paginated.pages
    return render_template('booking_list.html', bookings=bookings, total_count=total_count, total_pages=total_pages, page=page)

class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), nullable=False)

class TravelLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    travel_details = db.Column(db.String(200), nullable=False)

# Routes
@app.route('/payment/<int:booking_id>', methods=['GET', 'POST'])
def payment(booking_id):
    booking = TravelBooking.query.get_or_404(booking_id)
    user = User.query.get(booking.user_id)
    if request.method == 'POST':
        card_number = request.form.get('card_number', '').replace(' ', '')
        cvc = request.form.get('cvc', '').strip()
        card_name = request.form.get('card_name', '').strip()
        errors = []
        if not card_number or not card_number.isdigit() or len(card_number) not in [16, 17, 18, 19]:
            errors.append('Enter a valid card number (16-19 digits).')
        if not cvc or not cvc.isdigit() or len(cvc) not in [3, 4]:
            errors.append('Enter a valid CVC (3 or 4 digits).')
        if not card_name:
            errors.append('Name on card is required.')
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('payment.html', booking=booking, user=user)
        # Here you would process payment details
        # Mark all unpaid bills for this user as paid
        unpaid_bills = Bill.query.filter_by(user_id=user.id, status='Unpaid').all()
        for bill in unpaid_bills:
            bill.status = 'Paid'
        db.session.commit()
        # Send SMS after payment
        if booking.phone_number:
            sms_message = f"Dear {booking.name}, your payment for booking to {booking.destination} on {booking.date} is successful. Thank you for choosing Road Travels!"
            send_sms(booking.phone_number, sms_message)
        flash('Payment successful! Your booking is confirmed.', 'success')
        return redirect(url_for('dashboard', user_id=user.id))
    return render_template('payment.html', booking=booking, user=user)

# Cancel Booking Route
@app.route('/cancel_booking/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    booking = TravelBooking.query.get_or_404(booking_id)
    user_id = booking.user_id
    db.session.delete(booking)
    db.session.commit()
    flash('Booking cancelled.', 'danger')
    return redirect(url_for('dashboard', user_id=user_id))
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        phone = request.form['phone']
        password = request.form['password']
        user = User.query.filter_by(phone_number=phone).first()
        if user and check_password_hash(user.password, password):
            return redirect(url_for('dashboard', user_id=user.id))
        flash('Login Unsuccessful. Check phone number and password', 'danger')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        password = generate_password_hash(request.form['password'], method='pbkdf2:sha256')
        # Check if phone number already exists
        existing_user = User.query.filter_by(phone_number=phone).first()
        if existing_user:
            flash('Phone number already registered. Please use a different number or log in.', 'danger')
            return render_template('signup.html')
        new_user = User(name=name, phone_number=phone, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created successfully!', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/dashboard/<int:user_id>')
def dashboard(user_id):
    user = User.query.get(user_id)
    bookings = TravelBooking.query.filter_by(user_id=user.id).all()
    bills = Bill.query.filter_by(user_id=user.id).all()
    travel_logs = TravelLog.query.filter_by(user_id=user.id).all()
    return render_template('dashboard.html', user=user, bookings=bookings, bills=bills, travel_logs=travel_logs)

@app.route('/book_transport/<int:user_id>', methods=['GET', 'POST'])
def book_transport(user_id):
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone_number = request.form.get('phone_number', '').strip()
        date = request.form.get('date', '').strip()
        adults = request.form.get('adults')
        children = request.form.get('children')
        status = request.form.get('status', '').strip()
        bus_name = request.form.get('bus_name', '').strip()
        provider = request.form.get('provider', 'Road Travels')
        price = request.form.get('price')
        currency = request.form.get('currency', '').strip()
        source_state = request.form.get('source_state', '').strip()
        source_city = request.form.get('source_city', '').strip()
        destination_state = request.form.get('destination_state', '').strip()
        destination_city = request.form.get('destination_city', '').strip()

        errors = []
        # Validation
        if not name:
            errors.append('Customer name is required.')
        if not phone_number:
            errors.append('Mobile number is required.')
        elif not phone_number.startswith('+') or not phone_number[1:].isdigit() or len(phone_number) < 11 or len(phone_number) > 16:
            errors.append('Enter mobile number in format +91994026XXXX (country code required).')
        if not date:
            errors.append('Travel date is required.')
        if not adults or not adults.isdigit() or int(adults) < 1:
            errors.append('At least one adult is required.')
        if children is None or not children.isdigit() or int(children) < 0:
            errors.append('Children must be 0 or more.')
        if not status:
            errors.append('Status is required.')
        if not bus_name:
            errors.append('Bus name is required.')
        if not price or not price.replace('.', '', 1).isdigit() or float(price) < 0:
            errors.append('Valid price is required.')
        if not currency:
            errors.append('Currency is required.')
        if not source_state or not source_city:
            errors.append('Source state and city are required.')
        if not destination_state or not destination_city:
            errors.append('Destination state and city are required.')
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('book_transport.html', user_id=user_id)

        adults = int(adults)
        children = int(children)
        seats = adults + children
        booking_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        source = f"{source_state} - {source_city}" if source_state and source_city else ''
        destination = f"{destination_state} - {destination_city}" if destination_state and destination_city else ''
        new_booking = TravelBooking(
            user_id=user_id,
            name=name,
            date=date,
            booking_date=booking_date,
            destination=destination,
            travel_class='',
            adults=adults,
            children=children,
            status=status,
            bus_name=bus_name,
            provider=provider,
            seats=seats,
            price=float(price),
            currency=currency,
            phone_number=phone_number
        )
        db.session.add(new_booking)
        db.session.commit()
        # Create Bill entry
        new_bill = Bill(user_id=user_id, amount=float(price), status='Unpaid')
        db.session.add(new_bill)
        # Create TravelLog entry
        travel_details = f"{name} booked {bus_name} to {destination} on {date}"
        new_log = TravelLog(user_id=user_id, travel_details=travel_details)
        db.session.add(new_log)
        db.session.commit()
        sms_message = f"Dear {name}, your booking for {destination} on {date} is confirmed. Thank you for choosing Road Travels!"
        send_sms(phone_number, sms_message)
        return redirect(url_for('payment', booking_id=new_booking.id))
    return render_template('book_transport.html', user_id=user_id)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
