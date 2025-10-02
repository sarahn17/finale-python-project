from flask import Flask, render_template, request, redirect, url_for
from flask_pymongo import PyMongo
from bson.objectid import ObjectId   # ✅ Fix for ObjectId
from datetime import datetime

app = Flask(__name__)

# MongoDB connection (make sure MongoDB is running locally)
app.config["MONGO_URI"] = "mongodb://localhost:27017/vaccinationDB"
mongo = PyMongo(app)

@app.route('/')
def index():
    patients = mongo.db.patients.find()
    return render_template('index.html', patients=patients)

@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        name = request.form['name']
        dob = request.form['dob']
        mongo.db.patients.insert_one({
            'name': name,
            'dob': dob,
            'vaccines': []
        })
        return redirect(url_for('index'))
    return render_template('add_patient.html')

@app.route('/add_vaccine/<patient_id>', methods=['GET', 'POST'])
def add_vaccine(patient_id):
    patient = mongo.db.patients.find_one({'_id': ObjectId(patient_id)})
    if request.method == 'POST':
        vaccine = request.form['vaccine']
        date = request.form['date']
        mongo.db.patients.update_one(
            {'_id': patient['_id']},
            {'$push': {'vaccines': {'name': vaccine, 'date': date}}}
        )
        return redirect(url_for('view_records', patient_id=patient_id))
    return render_template('add_vaccine.html', patient=patient)

@app.route('/view_records/<patient_id>')
def view_records(patient_id):
    patient = mongo.db.patients.find_one({'_id': ObjectId(patient_id)})
    return render_template('view_records.html', patient=patient)

if __name__ == '__main__':
    app.run(debug=True)
