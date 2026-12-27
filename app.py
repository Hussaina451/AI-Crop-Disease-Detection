
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from PIL import Image
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import io
import os
import numpy as np

# Project folder location
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=BASE_DIR,
    static_folder=BASE_DIR,
    static_url_path="/static"
)

# Session and upload settings
app.secret_key = 'innovix_crop_health_2026'
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024

# Database setup
DB_PATH = os.path.join(BASE_DIR, 'users.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)

    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# Load AI model
model = None
labels = []

model_path = os.path.join(BASE_DIR, 'crop_model.keras')
labels_path = os.path.join(BASE_DIR, 'labels.txt')

if os.path.exists(model_path) and os.path.exists(labels_path):
    import tensorflow as tf

    model = tf.keras.models.load_model(model_path)
    model.predict(np.zeros((1,224,224,3)),verbose=0)
    with open(labels_path, encoding='utf-8') as f:
        labels = f.read().splitlines()


# Home page
@app.route('/')
def home():
    return render_template(
        'index.html',
        user_email=session.get('user_email')
    )


# Signup page
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not name or not email or len(password) < 8:
            return 'Enter all details. Password must have at least 8 characters.'

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect(DB_PATH)

            conn.execute(
                'INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
                (name, email, hashed_password)
            )

            conn.commit()
            conn.close()

            return redirect(url_for('login'))

        except sqlite3.IntegrityError:
            return 'This email is already registered. Please login.'

    return render_template('signup.html')


# Login page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        conn = sqlite3.connect(DB_PATH)

        user = conn.execute(
            'SELECT password FROM users WHERE email = ?',
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user[0], password):

            session['user_email'] = email

            return redirect(url_for('home'))

        return 'Invalid email or password. Please try again.'

    return render_template('login.html')


# Logout
@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('login'))


# Crop disease prediction
@app.post('/predict')
def predict():

    if 'user_email' not in session:
        return jsonify(error='Please login first.'), 401

    if 'image' not in request.files:
        return jsonify(error='Select an image first.'), 400

    try:
        im = Image.open(
            io.BytesIO(request.files['image'].read())
        )

        im.load()
        im = im.convert('RGB')

    except Exception:
        return jsonify(error='Invalid image file.'), 400

    if min(im.size) < 64:
        return jsonify(
            error='Please upload a clearer, larger image.'
        ), 400

    if model is None:
        return jsonify(
            error='AI model not trained yet.'
        ), 503

    x = np.asarray(
        im.resize((224, 224)),
        dtype='float32'
    )[None, ...]

    scores = model.predict(x, verbose=0)[0]

    i = int(np.argmax(scores))
    confidence = float(scores[i])

    if confidence < 0.70:

        return jsonify(
            disease='Uncertain',
            confidence=round(confidence * 100, 1),
            guidance='Upload a clearer photo or consult an agriculture expert.'
        )

    return jsonify(
        disease=labels[i],
        confidence=round(confidence * 100, 1),
        guidance='Consult a local agriculture expert before treatment. Avoid applying chemicals based only on this prediction.'
    )


# File size error
@app.errorhandler(413)
def too_large(e):

    return jsonify(
        error='Image must be under 8 MB.'
    ), 413


# Run application
if __name__ == '__main__':
    app.run(debug=True)


