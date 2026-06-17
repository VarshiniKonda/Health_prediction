from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import re
import os
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

app = Flask(__name__)
app.secret_key = "health_prediction_secret"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///patients.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    glucose = db.Column(db.Float, nullable=False)
    haemoglobin = db.Column(db.Float, nullable=False)
    cholesterol = db.Column(db.Float, nullable=False)
    remarks = db.Column(db.String(300))

def predict_health(glucose, haemoglobin, cholesterol):
    prompt = f"""

    Patient Data:
    Glucose: {glucose}
    Haemoglobin: {haemoglobin}
    Cholesterol: {cholesterol}

    Return ONLY:
    Condition(s): ...
    Remark: ...

    Maximum 20 words.
    """

    try:

        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=80
        )

        return response.choices[0].message.content

    except Exception as e:

        return f"AI Prediction Failed: {str(e)}"


@app.route('/')
def home():
    patients = Patient.query.all()
    return render_template("index.html", patients=patients)


@app.route('/add', methods=['GET', 'POST'])
def add_patient():

    if request.method == 'POST':

        fullname = request.form['fullname']
        dob = request.form['dob']
        email = request.form['email']

        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'

        if not re.match(email_pattern, email):
            flash("Invalid Email Address")
            return redirect(url_for('add_patient'))

        dob_date = datetime.strptime(dob, "%Y-%m-%d")

        if dob_date > datetime.now():
            flash("DOB cannot be a future date")
            return redirect(url_for('add_patient'))

        try:
            glucose = float(request.form['glucose'])
            haemoglobin = float(request.form['haemoglobin'])
            cholesterol = float(request.form['cholesterol'])
        except:
            flash("Blood values must be numeric")
            return redirect(url_for('add_patient'))

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        patient = Patient(
            fullname=fullname,
            dob=dob,
            email=email,
            glucose=glucose,
            haemoglobin=haemoglobin,
            cholesterol=cholesterol,
            remarks=remarks
        )

        db.session.add(patient)
        db.session.commit()

        return redirect('/')

    return render_template("add_patient.html")


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_patient(id):

    patient = Patient.query.get_or_404(id)

    if request.method == 'POST':

        fullname = request.form['fullname']
        dob = request.form['dob']
        email = request.form['email']

        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'

        if not re.match(email_pattern, email):
            flash("Invalid Email Address")
            return redirect(url_for('edit_patient', id=id))

        dob_date = datetime.strptime(dob, "%Y-%m-%d")

        if dob_date > datetime.now():
            flash("DOB cannot be a future date")
            return redirect(url_for('edit_patient', id=id))

        try:
            glucose = float(request.form['glucose'])
            haemoglobin = float(request.form['haemoglobin'])
            cholesterol = float(request.form['cholesterol'])
        except:
            flash("Blood values must be numeric")
            return redirect(url_for('edit_patient', id=id))

        patient.fullname = fullname
        patient.dob = dob
        patient.email = email
        patient.glucose = glucose
        patient.haemoglobin = haemoglobin
        patient.cholesterol = cholesterol

        patient.remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        db.session.commit()

        return redirect('/')

    return render_template(
        "edit_patient.html",
        patient=patient
    )


@app.route('/delete/<int:id>')
def delete_patient(id):

    patient = Patient.query.get_or_404(id)

    db.session.delete(patient)
    db.session.commit()

    return redirect('/')


if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)