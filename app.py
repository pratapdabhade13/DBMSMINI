from flask import Flask, render_template, request, redirect, session, jsonify, flash
import mysql.connector
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# ---- MySQL Configuration ----
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1305',
    'database': 'events_db'
}

# ---- Helper: Get DB connection ----
def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# ---- Initialize Database Tables ----
def init_db():
    conn = get_db_connection()
    c = conn.cursor()

    # Users Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fullname VARCHAR(255),
            email VARCHAR(255) UNIQUE,
            password VARCHAR(255)
        )
    ''')

    # Registrations Table (JSON column for full form data)
    c.execute('''
        CREATE TABLE IF NOT EXISTS registrations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fullname VARCHAR(255),
            email VARCHAR(255),
            phone VARCHAR(50),
            category VARCHAR(255),
            added_at DATETIME,
            details JSON
        )
    ''')

    conn.commit()
    c.close()
    conn.close()
    print("✅ Database Initialized Successfully")

init_db()

# -------------------- ROUTES --------------------

# ---- Entry Page ----
@app.route('/')
def index():
    return render_template('index.html')

# ---- Register ----
@app.route('/register', methods=['GET','POST'])
def register():
    error = None
    if request.method == 'POST':
        fullname = request.form.get('fullname', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm_password', '').strip()
        if password != confirm:
            error = "Passwords do not match!"
        else:
            try:
                conn = get_db_connection()
                c = conn.cursor()
                c.execute("INSERT INTO users (fullname, email, password) VALUES (%s, %s, %s)",
                          (fullname, email, password))
                conn.commit()
                c.close()
                conn.close()
                return redirect('/login')
            except mysql.connector.errors.IntegrityError:
                error = "Email already registered!"
    return render_template('register.html', error=error)

# ---- Login ----
@app.route('/login', methods=['GET','POST'])
def login():
    error = None
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = c.fetchone()
        c.close()
        conn.close()
        if user:
            session['user'] = email
            session['fullname'] = user[1]
            return redirect('/home')
        else:
            error = "Invalid credentials!"
    return render_template('login.html', error=error)

# ---- Logout ----
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# ---- Home ----
@app.route('/home')
def home():
    if 'user' not in session:
        return redirect('/login')
    return render_template('main.html', user=session['user'], fullname=session['fullname'])

# ---- Sponsors ----
@app.route('/sponsors')
def sponsors():
    if 'user' not in session:
        return redirect('/login')
    return render_template('sponsors.html')

# ---- Helpline ----
@app.route('/helpline')
def helpline():
    if 'user' not in session:
        return redirect('/login')
    return render_template('helpline.html')

# ---- Dynamic Form Pages ----
@app.route('/form/<page>')
def form_page(page):
    if 'user' not in session:
        return redirect('/login')
    allowed_pages = ['ai', 'music', 'tech', 'food', 'flight', 'hotel', 'car']
    if page in allowed_pages:
        return render_template(f'form_{page}.html')
    return "Page not found", 404

# ---- Save Registration (JSON compatible) ----
def save_registration(form, category):
    # duplicate columns वगळा
    skip_keys = ['fullname', 'email', 'phone']  
    details_dict = {}

    # फक्त extra fields JSON dictionary मध्ये add करा
    for key, value in form.items():
        if key not in skip_keys and value.strip():
            details_dict[key] = value.strip()

    # dictionary → JSON string
    details_json = json.dumps(details_dict)  # valid JSON

    # Database मध्ये insert करा
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO registrations (fullname, email, phone, category, added_at, details)
        VALUES (%s, %s, %s, %s, %s, %s)
    ''', (
        form.get('fullname', session.get('fullname', '')),
        form.get('email', session.get('user', '')),
        form.get('phone', 'N/A'),
        category,
        datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
        details_json  # valid JSON
    ))
    conn.commit()
    c.close()
    conn.close()

# ---- Submit Form ----
@app.route('/submit_form/<category>', methods=['POST'])
def submit_form(category):
    allowed_categories = ['ai', 'music', 'tech', 'food', 'flight', 'hotel', 'car']
    if category in allowed_categories:
        category_name = {
            'ai': 'AI Workshop',
            'music': 'Music Concert',
            'tech': 'Tech Conference',
            'food': 'Food Festival',
            'flight': 'Flight Booking',
            'hotel': 'Hotel Booking',
            'car': 'Car Rental'
        }[category]
        save_registration(request.form, category_name)
        return render_template('success.html', message="Form submitted successfully!")
    else:
        return render_template('error.html', message="Invalid category!")

# ---- DBMS Page (View All Registrations) ----
@app.route('/dbms')
def dbms():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM registrations ORDER BY id ASC")
    rows = cursor.fetchall()

    registrations = []
    for row in rows:
        reg = {
            'id': row[0],
            'fullname': row[1],
            'email': row[2],
            'phone': row[3],
            'category': row[4],
            'added_at': row[5],
            'details': row[6]
        }

        # details text नीट दिसण्यासाठी
        if reg['details']:
            reg['details'] = reg['details'].replace('\\n', '\n')

        registrations.append(reg)

    cursor.close()
    conn.close()

    return render_template('dbms.html', registrations=registrations)

# ---- Delete Single Entry (AJAX) ----
@app.route('/delete_registration/<int:id>', methods=['POST'])
def delete_registration(id):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('DELETE FROM registrations WHERE id=%s', (id,))
    conn.commit()
    c.close()
    conn.close()
    return jsonify({'success': True})

# ---- Delete All Entries (AJAX) ----
@app.route('/delete_all_registrations', methods=['POST'])
def delete_all_registrations():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('DELETE FROM registrations')
    conn.commit()
    c.close()
    conn.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, threaded=True)
