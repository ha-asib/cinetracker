import hashlib
import secrets
from flask import Flask, redirect, render_template, request, session, url_for
import mysql.connector

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change to a secure secret key in production

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',         # Default XAMPP MySQL user
    'password': '',         # Default XAMPP MySQL password
    'database': 'media_db' , # Change to your actual phpMyAdmin database name
    'use_pure': True
}

def get_db_connection():
    """Establishes connection to the MySQL database."""
    return mysql.connector.connect(**DB_CONFIG)

def hash_password(password, salt=None):
    """Hashes a password using PBKDF2 SHA-256 with a unique random salt."""
    if salt is None:
        salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    )
    return key.hex(), salt

# ----------------- ROUTES -----------------

@app.route('/')
def home():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    message = None
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not username or not email or not password:
            error = "All fields are required."
        else:
            pwd_hash, salt = hash_password(password)
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO User (username, email, password_hash, salt) VALUES (%s, %s, %s, %s)",
                    (username, email, pwd_hash, salt)
                )
                conn.commit()
                cursor.close()
                conn.close()
                message = "Account created successfully! You can now log in."
            except mysql.connector.Error as err:
                if err.errno == 1062:
                    error = "Username or Email is already registered."
                else:
                    error = f"Database Error ({err.errno}): {err.msg}"

    return render_template('signup.html', message=message, error=error)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT username, password_hash, salt FROM User WHERE username = %s", (username,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()

            if user:
                computed_hash, _ = hash_password(password, user['salt'])
                if computed_hash == user['password_hash']:
                    session['username'] = user['username']
                    return redirect(url_for('dashboard'))
                else:
                    error = "Invalid username or password."
            else:
                error = "Invalid username or password."
        except mysql.connector.Error as err:
            error = f"Database Connection Error ({err.errno}): {err.msg}"

    return render_template('login.html', error=error)

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    films_count = 0
    shows_count = 0

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM User_Stats WHERE username = %s", (username,))
        user_stats = cursor.fetchone()
        cursor.close()
        conn.close()
        if user_stats:
            films_count = user_stats.get('films_watched_number', 0)
            shows_count = user_stats.get('shows_watched_number', 0)
    except Exception:
        pass

    return render_template('dashboard.html', username=username, films_count=films_count, shows_count=shows_count)

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/lists')
def my_lists():
    if 'username' not in session:
        return redirect(url_for('login'))

    lists = []
    error = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT list_id, list_name, description, created_at "
            "FROM User_List WHERE username = %s ORDER BY created_at DESC",
            (session['username'],)
        )
        lists = cursor.fetchall()
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        error = f"Database Error ({err.errno}): {err.msg}"

    return render_template('lists.html', lists=lists, error=error)


@app.route('/lists/create', methods=['POST'])
def create_list():
    if 'username' not in session:
        return redirect(url_for('login'))

    list_name = request.form.get('list_name', '').strip()
    description = request.form.get('description', '').strip()

    if list_name:
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO User_List (username, list_name, description) VALUES (%s, %s, %s)",
                (session['username'], list_name, description)
            )
            conn.commit()
            cursor.close()
            conn.close()
        except mysql.connector.Error:
            pass

    return redirect(url_for('my_lists'))


@app.route('/lists/delete/<int:list_id>', methods=['POST'])
def delete_list(list_id):
    if 'username' not in session:
        return redirect(url_for('login'))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM User_List WHERE list_id = %s AND username = %s",
            (list_id, session['username'])
        )
        conn.commit()
        cursor.close()
        conn.close()
    except mysql.connector.Error:
        pass

    return redirect(url_for('my_lists'))

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
