from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import date
import os

app = Flask(__name__)

# Database Configuration (Render compatible)
database_url = os.environ.get("DATABASE_URL")

if database_url:
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ---------------------------
# Database Model
# ---------------------------
class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slot_date = db.Column(db.String(20))
    time = db.Column(db.String(20))
    max_meetings = db.Column(db.Integer)
    bookings = db.Column(db.Integer, default=0)


# ---------------------------
# Time Options
# ---------------------------
times = [
    "09:00 AM","10:00 AM","11:00 AM",
    "12:00 PM","01:00 PM","02:00 PM",
    "03:00 PM","04:00 PM","05:00 PM"
]


with app.app_context():
    db.create_all()


# ---------------------------
# Main Route
# ---------------------------
@app.route('/', methods=['GET', 'POST'])
def index():
    today = str(date.today())

    # Save Manager Configuration
    if request.method == "POST" and "save_config" in request.form:

        max_meetings = int(request.form['max_meetings'])
        selected_slots = request.form.getlist("slots")

        Slot.query.filter_by(slot_date=today).delete()

        for t in selected_slots:
            new_slot = Slot(
                slot_date=today,
                time=t,
                max_meetings=max_meetings,
                bookings=0
            )
            db.session.add(new_slot)

        db.session.commit()

        return redirect(url_for('index'))

    # Book Slot
    if request.method == "POST" and "book_slot" in request.form:

        slot_id = int(request.form["book_slot"])
        slot = Slot.query.get(slot_id)

        if slot and slot.bookings < slot.max_meetings:
            slot.bookings += 1
            db.session.commit()

        return redirect(url_for('index'))

    slots = Slot.query.filter_by(slot_date=today).all()

    return render_template("index.html", times=times, slots=slots)


# Required for Render
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)