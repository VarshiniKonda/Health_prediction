# Health Prediction Application

## Overview

The Health Prediction Application is a Flask-based web application that allows users to manage patient records and predict possible health risks using an external AI API.

## Features

* Create Patient Records
* View Patient Records
* Update Patient Records
* Delete Patient Records
* Email Validation
* Date of Birth Validation
* Numeric Validation for Blood Test Values
* SQLite Database Storage
* AI-Powered Health Prediction
* Bootstrap Responsive User Interface

## Technologies Used

* Python
* Flask
* SQLite
* Bootstrap 5
* OpenRouter API
* HTML/CSS

## Patient Information

The application stores:

* Full Name
* Date of Birth
* Email Address
* Glucose
* Haemoglobin
* Cholesterol
* AI Generated Remarks

## How to Run

### Install Dependencies

pip install -r requirements.txt

### Run Application

python app.py

### Open Browser

http://127.0.0.1:5000

## AI Integration

The application sends patient blood test values (Glucose, Haemoglobin, and Cholesterol) to the OpenRouter AI API. The AI analyzes the values and generates possible health conditions and medical remarks, which are displayed in the Remarks field.