from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///booking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
db = SQLAlchemy(app)


class Accommodation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(200))


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    guest_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    checkin_date = db.Column(db.Date, nullable=False)
    checkout_date = db.Column(db.Date, nullable=False)
    accommodation_id = db.Column(db.Integer, db.ForeignKey('accommodation.id'), nullable=False)
    accommodation = db.relationship('Accommodation', backref=db.backref('bookings', lazy=True))

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    accommodations = Accommodation.query.all()
    return render_template('search.html', accommodations=accommodations)

@app.route('/admin')
def admin():
    accommodations = Accommodation.query.all()
    return render_template('admin.html', accommodations=accommodations)

@app.route('/admin/add', methods=['GET', 'POST'])
def add_accommodation():
    if request.method == 'POST':
        name = request.form['name']
        location = request.form['location']
        price = float(request.form['price'])
        description = request.form['description']
        image_url = request.form['image_url']

        new_acc = Accommodation(name=name, location=location, price=price,
                              description=description, image_url=image_url)
        db.session.add(new_acc)
        db.session.commit()
        flash('Accommodation added successfully!')
        return redirect(url_for('admin'))
    return render_template('add_edit.html', accommodation=None)

@app.route('/admin/edit/<int:id>', methods=['GET', 'POST'])
def edit_accommodation(id):
    acc = Accommodation.query.get_or_404(id)
    if request.method == 'POST':
        acc.name = request.form['name']
        acc.location = request.form['location']
        acc.price = float(request.form['price'])
        acc.description = request.form['description']
        acc.image_url = request.form['image_url']

        db.session.commit()
        flash('Accommodation updated successfully!')
        return redirect(url_for('admin'))
    return render_template('add_edit.html', accommodation=acc)

@app.route('/admin/delete/<int:id>')
def delete_accommodation(id):
    acc = Accommodation.query.get_or_404(id)
    db.session.delete(acc)
    db.session.commit()
    flash('Accommodation deleted successfully!')
    return redirect(url_for('admin'))

@app.route('/book/<int:id>', methods=['GET', 'POST'])
def book(id):
    acc = Accommodation.query.get_or_404(id)
    if request.method == 'POST':
        guest_name = request.form['guest_name']
        email = request.form['email']
        phone = request.form['phone']
        checkin = datetime.strptime(request.form['checkin'], '%Y-%m-%d').date()
        checkout = datetime.strptime(request.form['checkout'], '%Y-%m-%d').date()

        booking = Booking(guest_name=guest_name, email=email, phone=phone,
                         checkin_date=checkin, checkout_date=checkout,
                         accommodation_id=id)
        db.session.add(booking)
        db.session.commit()
        flash('Booking successful!')
        return redirect(url_for('home'))
    return render_template('book.html', accommodation=acc)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
