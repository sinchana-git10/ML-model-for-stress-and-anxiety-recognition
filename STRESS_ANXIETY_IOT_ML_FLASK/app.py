from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import numpy as np
import pickle
import os
from datetime import datetime
import telepot

bot = telepot.Bot("7954293074:AAH0rKczaKl7GlxHmvw6Y3F5Kqat1_lPoF0")
ch_id = "8225369478"

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['DATABASE'] = 'users.db'

# Global variables for mo\dels
model = None
scaler = None
le = None

# Load ML model and preprocessing objects
def load_ml_models():
    global model, scaler, le
    try:
        model_path = "models/best_model.pkl"
        scaler_path = "models/scaler.pkl"
        le_path = "models/label_encoder.pkl"
        
        # Check if files exist
        if not os.path.exists(model_path):
            print(f"Error: {model_path} not found!")
            return False
        if not os.path.exists(scaler_path):
            print(f"Error: {scaler_path} not found!")
            return False
        if not os.path.exists(le_path):
            print(f"Error: {le_path} not found!")
            return False
        
        # Load files
        print("Loading models...")
        with open(model_path, "rb") as f:
            model = pickle.load(f)
        print(f"Model loaded: {type(model)}")
        
        with open(scaler_path, "rb") as f:
            scaler = pickle.load(f)
        print(f"Scaler loaded: {type(scaler)}")
        
        with open(le_path, "rb") as f:
            le = pickle.load(f)
        print(f"Label encoder loaded: {type(le)}")
        
        print("All models loaded successfully!")
        return True
    except Exception as e:
        print(f"Error loading models: {e}")
        import traceback
        traceback.print_exc()
        return False


# Database initialization
def init_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Predictions history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            blood_pressure INTEGER,
            oxygen REAL,
            temperature REAL,
            heartbeat INTEGER,
            sweat INTEGER,
            ecg INTEGER,
            prediction_result TEXT,
            confidence REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()


# Database helper functions
def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn


def save_prediction(user_id, data, result, confidence):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO predictions (user_id, blood_pressure, oxygen, temperature, heartbeat, sweat, ecg, prediction_result, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, data['bp'], data['ox'], data['temp'], data['hb'], data['sw'], data['ecg'], result, confidence))
    conn.commit()
    conn.close()


def get_user_predictions(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM predictions 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    ''', (user_id,))
    predictions = cursor.fetchall()
    conn.close()
    return predictions


# Routes
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                         (username, email, password))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists!', 'error')
        finally:
            conn.close()
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials!', 'error')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', username=session['username'])


@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            # Check if models are loaded
            if model is None or scaler is None or le is None:
                flash('Error: ML models are not loaded. Please restart the application.', 'error')
                return redirect(url_for('predict'))
            
            # Get form data
            bp = int(request.form['blood_pressure'])
            ox = float(request.form['oxygen'])
            temp = float(request.form['temperature'])
            hb = int(request.form['heartbeat'])
            sw = int(request.form['sweat'])
            ecg = int(request.form['ecg'])
            
            # Prepare input data
            input_data = np.array([[bp, ox, temp, hb, sw, ecg]])
            
            # Scale the features
            input_scaled = scaler.transform(input_data)
            
            # Predict
            pred_encoded = model.predict(input_scaled)[0]
            pred_label = le.inverse_transform([pred_encoded])[0]
            
            # Get prediction probabilities for confidence
            probabilities = model.predict_proba(input_scaled)[0]
            confidence = max(probabilities) * 100
            
            # Map numeric predictions to class names
            class_names = {0: "Anxiety", 1: "Normal", 2: "Stress"}
            result = class_names.get(int(pred_encoded), "Unknown")
            
            # Save prediction to database
            data = {'bp': bp, 'ox': ox, 'temp': temp, 'hb': hb, 'sw': sw, 'ecg': ecg}
            save_prediction(session['user_id'], data, result, confidence)
            
            alert_message = (
                f"⚠️ *Health Alert!*\n\n"
                f"🩺 Condition: *{result}*\n"
                f"📊 Confidence: {confidence:.2f}%\n\n"
                f"Details:\n"
                f"• BP: {bp}\n"
                f"• Oximeter: {ox}\n"
                f"• Temperature: {temp}\n"
                f"• Heartbeat: {hb}\n"
                f"• Sweat: {sw}\n"
                f"• ECG: {ecg}"
            )

            # Send message with Markdown formatting
            bot.sendMessage(ch_id, alert_message, parse_mode='Markdown')
            return render_template('result.html', 
                                 result=result, 
                                 confidence=round(confidence, 2),
                                 input_data=data)
            
        except Exception as e:
            print(f"Prediction error: {e}")
            import traceback
            traceback.print_exc()
            flash(f'Error in prediction: {str(e)}', 'error')
            return redirect(url_for('predict'))
    
    # GET request - fetch IoT data
    try:
        import requests
        dataa = requests.get("https://api.thingspeak.com/channels/3110936/feeds.json?api_key=MIJAMJ9K2PCFRSTM&results=2")
        bp = dataa.json()['feeds'][-1]['field1']
        oxy = dataa.json()['feeds'][-1]['field2']
        temp = dataa.json()['feeds'][-1]['field3']
        hb = dataa.json()['feeds'][-1]['field4']
        sweat = dataa.json()['feeds'][-1]['field5']
        ecg = dataa.json()['feeds'][-1]['field6']
    except Exception as e:
        print(f"Error fetching IoT data: {e}")
        bp = oxy = temp = hb = sweat = ecg = 0
    
    return render_template('predict.html', bp=bp, oxy=oxy, temp=temp, ecg=ecg, sweat=sweat, hb=hb)


@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    predictions = get_user_predictions(session['user_id'])
    return render_template('history.html', predictions=predictions)


if __name__ == '__main__':
    init_db()
    # Load models at startup
    if load_ml_models():
        print("✓ Application started successfully with models loaded")
    else:
        print("✗ Warning: Models could not be loaded. The app will run but predictions will fail.")
    app.run(debug=True)