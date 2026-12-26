import hashlib
import secrets
from functools import wraps
from flask import Flask, flash, redirect, render_template, request, session, url_for
import mysql.connector

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'cinetracker',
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


# ----------------- AUTH & DASHBOARD ROUTES -----------------
def login_required(view):
    """Redirects to the login page if nobody is logged in."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped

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
@login_required
def dashboard():
    username = session['username']
    films_count = 0
    shows_count = 0
    my_lists = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM User_Stats WHERE username = %s", (username,))
        user_stats = cursor.fetchone()
        if user_stats:
            films_count = user_stats.get('films_watched_number', 0)
            shows_count = user_stats.get('shows_watched_number', 0)
        cursor.close()
        conn.close()
    except Exception:
        pass

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        list_tbl = get_list_table_name(cursor)
        cursor.execute(
            f"SELECT list_id, list_name, description, created_at FROM {list_tbl} WHERE username = %s ORDER BY created_at DESC",
            (username,)
        )
        my_lists = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception:
        pass

    return render_template(
        'dashboard.html',
        username=username,
        films_count=films_count,
        shows_count=shows_count,
        my_lists=my_lists
    )

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

#----------------Fairuz--------------------------#
# ----------------- MOVIE HELPERS -----------------

MAX_REVIEW_LENGTH = 2000
RATING_ERROR = "Rating must be between 0.5 and 5 stars, in half-star steps."

def parse_rating(raw):
    """Returns (rating, error). Ratings are 0.5 to 5 stars in half steps.
    A blank rating is allowed and stored as NULL."""
    raw = (raw or '').strip()
    if raw == '':
        return None, None
    try:
        rating = float(raw)
    except ValueError:
        return None, RATING_ERROR
    if rating < 0.5 or rating > 5 or (rating * 2) != int(rating * 2):
        return None, RATING_ERROR
    return rating, None

def parse_runtime(raw):
    """Returns (runtime_minutes, error). Blank is allowed."""
    raw = (raw or '').strip()
    if raw == '':
        return None, None
    if not raw.isdigit() or int(raw) <= 0:
        return None, "Runtime must be a whole number of minutes."
    return int(raw), None

def update_avg_rating(cursor, media_id):
    """Recalculates Media.avg_rating (out of 5) from every user's logged ratings."""
    cursor.execute(
        """UPDATE Media
           SET avg_rating = (
               SELECT ROUND(AVG(rating), 2)
               FROM Log_Entry
               WHERE media_id = %s AND rating IS NOT NULL
           )
           WHERE media_id = %s""",
        (media_id, media_id)
    )

def get_movies():
    """Every movie in the database, for the dropdown on the log form."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT m.media_id, m.title
               FROM Media m JOIN Movies mv ON mv.media_id = m.media_id
               ORDER BY m.title"""
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    except mysql.connector.Error:
        return []

def run_query(cursor, sql, params):
    cursor.execute(sql, params)
    return cursor.fetchall()


# ----------------- MOVIE DIARY & LOGGING -----------------

@app.route('/movies')
@login_required
def movies():
    """User's movie diary, newest first."""
    logs = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT l.log_id, l.rating, l.review, l.logged_at,
                      m.title, mv.runtime, mv.director_name
               FROM Log_Entry l
               JOIN Media m ON m.media_id = l.media_id
               JOIN Movies mv ON mv.media_id = m.media_id
               WHERE l.username = %s
               ORDER BY l.logged_at DESC, l.log_id DESC""",
            (session['username'],)
        )
        logs = cursor.fetchall()
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        flash(f"Could not load your movie diary ({err.errno}): {err.msg}", 'error')

    return render_template('movies.html', logs=logs)

@app.route('/movies/log', methods=['GET', 'POST'])
@login_required
def log_movie():
    error = None
    form = {}

    if request.method == 'GET':
        form['media_id'] = request.args.get('movie', '')

    if request.method == 'POST':
        form = {
            'media_id': request.form.get('media_id', '').strip(),
            'rating': request.form.get('rating', ''),
            'review': request.form.get('review', '').strip(),
        }
        rating, rating_err = parse_rating(form['rating'])

        if not form['media_id'].isdigit():
            error = "Please choose a movie from the list."
        elif rating_err:
            error = rating_err
        elif len(form['review']) > MAX_REVIEW_LENGTH:
            error = f"Reviews can be at most {MAX_REVIEW_LENGTH} characters."
        else:
            media_id = int(form['media_id'])
            conn = None
            try:
                conn = get_db_connection()
                cursor = conn.cursor(dictionary=True)

                cursor.execute(
                    """SELECT m.title FROM Media m
                       JOIN Movies mv ON mv.media_id = m.media_id
                       WHERE m.media_id = %s""",
                    (media_id,)
                )
                movie = cursor.fetchone()

                if not movie:
                    error = "That movie isn't in the database."
                else:
                    cursor.execute(
                        "INSERT INTO Log_Entry (username, media_id, rating, review) VALUES (%s, %s, %s, %s)",
                        (session['username'], media_id, rating, form['review'] or None)
                    )
                    cursor.execute(
                        """INSERT INTO User_Watches (username, media_id, status)
                           VALUES (%s, %s, 'finished')
                           ON DUPLICATE KEY UPDATE status = 'finished'""",
                        (session['username'], media_id)
                    )
                    update_avg_rating(cursor, media_id)
                    conn.commit()
                    cursor.close()
                    flash(f"Logged “{movie['title']}”.", 'success')
                    return redirect(url_for('movies'))
            except mysql.connector.Error as err:
                if conn:
                    conn.rollback()
                error = f"Database Error ({err.errno}): {err.msg}"
            finally:
                if conn and conn.is_connected():
                    conn.close()

    return render_template(
        'log_movie.html', error=error, form=form, editing=False,
        movie_choices=get_movies(), max_review=MAX_REVIEW_LENGTH
    )

@app.route('/movies/<int:log_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_log(log_id):
    error = None
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT l.log_id, l.media_id, l.rating, l.review, m.title
               FROM Log_Entry l JOIN Media m ON m.media_id = l.media_id
               WHERE l.log_id = %s AND l.username = %s""",
            (log_id, session['username'])
        )
        log = cursor.fetchone()
        if not log:
            flash("That log entry doesn't exist.", 'error')
            return redirect(url_for('movies'))

        form = {
            'title': log['title'],
            'rating': '' if log['rating'] is None else str(log['rating']),
            'review': log['review'] or '',
        }

        if request.method == 'POST':
            form['rating'] = request.form.get('rating', '')
            form['review'] = request.form.get('review', '').strip()
            rating, rating_err = parse_rating(form['rating'])

            if rating_err:
                error = rating_err
            elif len(form['review']) > MAX_REVIEW_LENGTH:
                error = f"Reviews can be at most {MAX_REVIEW_LENGTH} characters."
            else:
                cursor.execute(
                    "UPDATE Log_Entry SET rating = %s, review = %s WHERE log_id = %s AND username = %s",
                    (rating, form['review'] or None, log_id, session['username'])
                )
                update_avg_rating(cursor, log['media_id'])
                conn.commit()
                flash(f"Updated “{log['title']}”.", 'success')
                return redirect(url_for('movies'))

        cursor.close()
    except mysql.connector.Error as err:
        error = f"Database Error ({err.errno}): {err.msg}"
        form = locals().get('form', {})
    finally:
        if conn and conn.is_connected():
            conn.close()

    return render_template(
        'log_movie.html', error=error, form=form, editing=True,
        movie_choices=[], max_review=MAX_REVIEW_LENGTH
    )

@app.route('/movies/<int:log_id>/delete', methods=['POST'])
@login_required
def delete_log(log_id):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT media_id FROM Log_Entry WHERE log_id = %s AND username = %s",
            (log_id, session['username'])
        )
        log = cursor.fetchone()
        if not log:
            flash("That log entry doesn't exist.", 'error')
            return redirect(url_for('movies'))

        media_id = log['media_id']
        cursor.execute(
            "DELETE FROM Log_Entry WHERE log_id = %s AND username = %s",
            (log_id, session['username'])
        )

        cursor.execute(
            "SELECT COUNT(*) AS n FROM Log_Entry WHERE username = %s AND media_id = %s",
            (session['username'], media_id)
        )
        if cursor.fetchone()['n'] == 0:
            cursor.execute(
                "DELETE FROM User_Watches WHERE username = %s AND media_id = %s",
                (session['username'], media_id)
            )

        update_avg_rating(cursor, media_id)
        conn.commit()
        cursor.close()
        flash("Log entry deleted.", 'success')
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        flash(f"Database Error ({err.errno}): {err.msg}", 'error')
    finally:
        if conn and conn.is_connected():
            conn.close()

    return redirect(url_for('movies'))

# ----------------- USERS & FOLLOWING -----------------

@app.route('/users')
@login_required
def search_users():
    """Search users, and show the selected user's followers, following, diary, and lists."""
    q = request.args.get('q', '').strip()
    selected = request.args.get('user', '').strip()
    me = session['username']
    results, followers, following, logs, user_lists = [], [], [], [], []
    user = None
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        if q:
            safe = q.replace('!', '!!').replace('%', '!%').replace('_', '!_')
            results = run_query(
                cursor,
                """SELECT username FROM User
                   WHERE username LIKE %s ESCAPE '!'
                   ORDER BY username LIMIT 20""",
                (f"%{safe}%",)
            )

        if selected:
            found = run_query(cursor, "SELECT * FROM User_Stats WHERE username = %s", (selected,))
            if found:
                user = found[0]
                list_tbl = get_list_table_name(cursor)
                user_lists = run_query(
                    cursor,
                    f"SELECT list_id, list_name, description FROM {list_tbl} WHERE username = %s ORDER BY created_at DESC",
                    (user['username'],)
                )
                followers = run_query(
                    cursor,
                    """SELECT follower_username AS username FROM User_Follows
                       WHERE following_username = %s ORDER BY follower_username""",
                    (user['username'],)
                )
                following = run_query(
                    cursor,
                    """SELECT following_username AS username FROM User_Follows
                       WHERE follower_username = %s ORDER BY following_username""",
                    (user['username'],)
                )
                logs = run_query(
                    cursor,
                    """SELECT l.rating, l.review, l.logged_at, m.title
                       FROM Log_Entry l
                       JOIN Media m ON m.media_id = l.media_id
                       JOIN Movies mv ON mv.media_id = m.media_id
                       WHERE l.username = %s
                       ORDER BY l.logged_at DESC, l.log_id DESC""",
                    (user['username'],)
                )
            else:
                flash("That user doesn't exist.", 'error')
    except mysql.connector.Error as err:
        flash(f"Could not load users ({err.errno}): {err.msg}", 'error')
    finally:
        if conn and conn.is_connected():
            conn.close()

    return render_template(
        'users.html', q=q, results=results, user=user,
        followers=followers, following=following, logs=logs,
        user_lists=user_lists,
        is_me=bool(user) and user['username'] == me,
        is_following=any(f['username'] == me for f in followers)
    )

def change_follow(username, follow):
    """Follows or unfollows a user, then returns to their profile."""
    me = session['username']
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        found = run_query(cursor, "SELECT username FROM User WHERE username = %s", (username,))
        if not found:
            flash("That user doesn't exist.", 'error')
            return redirect(url_for('search_users'))
        target = found[0]['username']

        if target == me:
            flash("You can't follow yourself.", 'error')
        else:
            if follow:
                sql = "INSERT IGNORE INTO User_Follows (follower_username, following_username) VALUES (%s, %s)"
            else:
                sql = "DELETE FROM User_Follows WHERE follower_username = %s AND following_username = %s"
            cursor.execute(sql, (me, target))
            conn.commit()
    except mysql.connector.Error as err:
        flash(f"Database Error ({err.errno}): {err.msg}", 'error')
    finally:
        if conn and conn.is_connected():
            conn.close()
    return redirect(url_for('search_users', user=username))

@app.route('/users/<path:username>/follow', methods=['POST'])
@login_required
def follow_user(username):
    return change_follow(username, True)

@app.route('/users/<path:username>/unfollow', methods=['POST'])
@login_required
def unfollow_user(username):
    return change_follow(username, False)


#----------------------Tethi---------------------------#

def get_list_table_name(cursor):
    """Detects whether table is named User_Lists or User_List."""
    try:
        cursor.execute("SHOW TABLES LIKE 'User_Lists'")
        if cursor.fetchone():
            return 'User_Lists'
    except Exception:
        pass
    return 'User_List'

def get_list_item_table_name(cursor):
    """Detects whether table is named List_Items or List_Movie."""
    try:
        cursor.execute("SHOW TABLES LIKE 'List_Items'")
        if cursor.fetchone():
            return 'List_Items'
    except Exception:
        pass
    return 'List_Movie'

# ----------------- CUSTOM USER LISTS -----------------

@app.route('/lists')
@login_required
def my_lists():
    lists = []
    error = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        list_tbl = get_list_table_name(cursor)
        cursor.execute(
            f"SELECT list_id, list_name, description, created_at FROM {list_tbl} WHERE username = %s ORDER BY created_at DESC",
            (session['username'],)
        )
        lists = cursor.fetchall()
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        error = f"Database Error ({err.errno}): {err.msg}"

    return render_template('lists.html', lists=lists, error=error)

@app.route('/lists/create', methods=['POST'])
@login_required
def create_list():
    list_name = request.form.get('list_name', '').strip()
    description = request.form.get('description', '').strip()

    if list_name:
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            list_tbl = get_list_table_name(cursor)
            cursor.execute(
                f"INSERT INTO {list_tbl} (username, list_name, description) VALUES (%s, %s, %s)",
                (session['username'], list_name, description)
            )
            conn.commit()
            cursor.close()
            conn.close()
        except mysql.connector.Error:
            pass

    return redirect(url_for('my_lists'))

@app.route('/lists/delete/<int:list_id>', methods=['POST'])
@login_required
def delete_list(list_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        list_tbl = get_list_table_name(cursor)
        cursor.execute(
            f"DELETE FROM {list_tbl} WHERE list_id = %s AND username = %s",
            (list_id, session['username'])
        )
        conn.commit()
        cursor.close()
        conn.close()
    except mysql.connector.Error:
        pass

    return redirect(url_for('my_lists'))

def get_list_by_id(cursor, list_id):
    """Returns list details regardless of who created it."""
    list_tbl = get_list_table_name(cursor)
    cursor.execute(
        f"SELECT list_id, list_name, description, username FROM {list_tbl} WHERE list_id = %s",
        (list_id,)
    )
    return cursor.fetchone()

def get_owned_list(cursor, list_id):
    """Returns the list only if it belongs to the logged-in user."""
    list_tbl = get_list_table_name(cursor)
    cursor.execute(
        f"SELECT list_id, list_name, description, username FROM {list_tbl} WHERE list_id = %s AND username = %s",
        (list_id, session['username'])
    )
    return cursor.fetchone()

@app.route('/lists/<int:list_id>')
@login_required
def list_detail(list_id):
    the_list, movies, choices, error = None, [], [], None
    is_owner = False
    like_count = 0
    is_liked = False
    comments = []
    me = session['username']

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        the_list = get_list_by_id(cursor, list_id)

        if the_list:
            is_owner = (the_list['username'] == me)
            item_tbl = get_list_item_table_name(cursor)

            cursor.execute(
                f"""SELECT m.media_id, m.title FROM {item_tbl} lm
                    JOIN Media m ON m.media_id = lm.media_id
                    WHERE lm.list_id = %s ORDER BY lm.added_at DESC""",
                (list_id,)
            )
            movies = cursor.fetchall()

            if is_owner:
                cursor.execute(
                    f"""SELECT m.media_id, m.title FROM Media m
                        JOIN Movies mv ON mv.media_id = m.media_id
                        WHERE m.media_id NOT IN (SELECT media_id FROM {item_tbl} WHERE list_id = %s)
                        ORDER BY m.title""",
                    (list_id,)
                )
                choices = cursor.fetchall()

            try:
                cursor.execute("SELECT COUNT(*) AS count FROM List_Like WHERE list_id = %s", (list_id,))
                like_count = cursor.fetchone()['count']
                cursor.execute("SELECT 1 FROM List_Like WHERE list_id = %s AND username = %s", (list_id, me))
                is_liked = bool(cursor.fetchone())
            except Exception:
                pass

            try:
                cursor.execute(
                    "SELECT username, comment_text, created_at FROM List_Comment WHERE list_id = %s ORDER BY created_at ASC",
                    (list_id,)
                )
                comments = cursor.fetchall()
            except Exception:
                pass

        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        error = f"Database Error ({err.errno}): {err.msg}"

    if not the_list and not error:
        flash("List not found.", "error")
        return redirect(url_for('my_lists'))

    return render_template(
        'list_detail.html',
        the_list=the_list,
        movies=movies,
        choices=choices,
        error=error,
        is_owner=is_owner,
        is_liked=is_liked,
        like_count=like_count,
        comments=comments
    )

@app.route('/lists/<int:list_id>/add', methods=['POST'])
@login_required
def add_movie_to_list(list_id):
    media_id = request.form.get('media_id', type=int)
    if media_id:
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            if get_owned_list(cursor, list_id):
                item_tbl = get_list_item_table_name(cursor)
                cursor.execute(
                    f"INSERT IGNORE INTO {item_tbl} (list_id, media_id) VALUES (%s, %s)",
                    (list_id, media_id)
                )
                conn.commit()
            cursor.close()
            conn.close()
        except mysql.connector.Error:
            pass

    return redirect(url_for('list_detail', list_id=list_id))

@app.route('/lists/<int:list_id>/remove/<int:media_id>', methods=['POST'])
@login_required
def remove_movie_from_list(list_id, media_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        if get_owned_list(cursor, list_id):
            item_tbl = get_list_item_table_name(cursor)
            cursor.execute(
                f"DELETE FROM {item_tbl} WHERE list_id = %s AND media_id = %s",
                (list_id, media_id)
            )
            conn.commit()
        cursor.close()
        conn.close()
    except mysql.connector.Error:
        pass

    return redirect(url_for('list_detail', list_id=list_id))

# ----------------- SEARCH (TETHI) -----------------

@app.route('/search')
@login_required
def movie_search():
    q = request.args.get('q', '').strip()
    kind = request.args.get('kind', 'title')
    results = []
    error = None

    if q:
        like = f"%{q}%"
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)

            if kind == 'list':
                list_tbl = get_list_table_name(cursor)
                cursor.execute(
                    f"SELECT list_id, list_name, description,username FROM {list_tbl} WHERE list_name LIKE  %s ORDER BY list_name",
                    (like,)
                )
            else:
                options = {
                    'title': ("m.title LIKE %s", (like,)),
                    'genre': (
                        "EXISTS (SELECT 1 FROM Media_Genre g WHERE g.media_id = m.media_id AND g.genre LIKE %s)",
                        (like,)
                    ),
                    'director': (
                        "(d.name LIKE %s OR mv.director_name LIKE %s)",
                        (like, like)
                    ),
                    'actor': (
                        "(mv.`cast` LIKE %s OR m.media_id IN (SELECT ai.media_id FROM Acts_In ai JOIN Actor a ON a.actor_id = ai.actor_id WHERE a.name LIKE %s))",
                        (like, like)
                    ),
                }
                where, params = options.get(kind, options['title'])
                cursor.execute(
                    f"""SELECT m.media_id, m.title,
                               COALESCE(d.name, mv.director_name) AS director_name, mv.runtime,
                               (SELECT GROUP_CONCAT(g.genre SEPARATOR ', ') FROM Media_Genre g WHERE g.media_id = m.media_id) AS genres
                        FROM Media m JOIN Movies mv ON mv.media_id = m.media_id
                        LEFT JOIN Director d ON d.director_id = m.director_id
                        WHERE {where} ORDER BY m.title""",
                    params
                )

            results = cursor.fetchall()
            cursor.close()
            conn.close()
        except mysql.connector.Error as err:
            error = f"Database Error ({err.errno}): {err.msg}"

    return render_template('search.html', q=q, kind=kind, results=results, error=error)

# ----------------- TV SHOWS & EPISODES (TETHI) -----------------

@app.route('/tv-shows')
@login_required
def tv_shows_page():
    conn = None
    shows = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """SELECT m.media_id, m.title,
                      ts.year_started, ts.year_ended,
                      ts.number_of_seasons,
                      COUNT(e.episode_id) AS episode_count
               FROM Media m
               JOIN TV_Shows ts ON ts.media_id = m.media_id
               LEFT JOIN Episodes e ON e.tv_show_id = ts.media_id
               GROUP BY m.media_id, m.title,
                        ts.year_started, ts.year_ended,
                        ts.number_of_seasons
               ORDER BY m.title"""
        )

        shows = cursor.fetchall()
        cursor.close()

    except mysql.connector.Error as err:
        flash(f"Could not load TV shows: {err.msg}", 'error')

    finally:
        if conn and conn.is_connected():
            conn.close()

    return render_template('tv_shows.html', shows=shows)

@app.route('/tv-shows/<int:tv_show_id>')
@login_required
def tv_show_detail(tv_show_id):
    conn = None
    show = None
    episodes = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """SELECT m.media_id, m.title,
                      ts.year_started, ts.year_ended,
                      ts.number_of_seasons
               FROM Media m
               JOIN TV_Shows ts ON ts.media_id = m.media_id
               WHERE ts.media_id = %s""",
            (tv_show_id,)
        )

        show = cursor.fetchone()

        if show:
            cursor.execute(
                """SELECT e.episode_id, e.episode_name, e.runtime,
                          ue.watched_at, ue.rating
                   FROM Episodes e
                   LEFT JOIN User_Episode ue
                       ON ue.episode_id = e.episode_id
                       AND ue.username = %s
                   WHERE e.tv_show_id = %s
                   ORDER BY e.episode_id""",
                (session['username'], tv_show_id)
            )

            episodes = cursor.fetchall()
            # Sahiba- LOOP TO FETCH COMMENTS FOR EACH EPISODE#
            for ep in episodes:
                cursor.execute(
                    """SELECT username, comment_text, created_at
                       FROM Comments_On
                       WHERE episode_id = %s
                       ORDER BY created_at ASC""",
                    (ep['episode_id'],)
                )
                ep['comments'] = cursor.fetchall()
            #  END LOOP 


        cursor.close()

    except mysql.connector.Error as err:
        flash(f"Could not load episodes: {err.msg}", 'error')

    finally:
        if conn and conn.is_connected():
            conn.close()

    if not show:
        flash("TV show not found.", 'error')
        return redirect(url_for('tv_shows_page'))

    return render_template('tv_show_detail.html', show=show, episodes=episodes)

@app.route('/episodes/<int:episode_id>/watched', methods=['POST'])
@login_required
def mark_episode_watched(episode_id):
    conn = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT episode_id FROM Episodes WHERE episode_id = %s", (episode_id,))

        if not cursor.fetchone():
            flash("Episode not found.", 'error')
        else:
            cursor.execute(
                """INSERT INTO User_Episode (username, episode_id)
                   VALUES (%s, %s)
                   ON DUPLICATE KEY UPDATE watched_at = CURRENT_TIMESTAMP""",
                (session['username'], episode_id)
            )

            conn.commit()
            flash("Episode marked as watched!", 'success')

        cursor.close()

    except mysql.connector.Error as err:
        flash(f"Could not update episode: {err.msg}", 'error')

    finally:
        if conn and conn.is_connected():
            conn.close()

    return redirect(request.referrer or url_for('tv_shows_page'))


#-------------------------Sahiba (Feature 5, 8 & 9)--------------------------------#

# ---Episode Comments----
@app.route('/episodes/<int:episode_id>/comment', methods=['POST'])
@login_required
def comment_episode(episode_id):
    comment_text = request.form.get('comment', '').strip()
    if not comment_text:
        flash("Comment cannot be empty.", 'error')
        return redirect(request.referrer or url_for('tv_shows_page'))

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Comments_On (username, episode_id, comment_text) VALUES (%s, %s, %s)",
            (session['username'], episode_id, comment_text)
        )
        conn.commit()
        cursor.close()
        flash("Comment posted!", 'success')
    except mysql.connector.Error as err:
        flash(f"Could not add comment ({err.errno}): {err.msg}", 'error')
    finally:
        if conn and conn.is_connected():
            conn.close()

    return redirect(request.referrer or url_for('tv_shows_page'))

# ---Rate Episode ---
@app.route('/episodes/<int:episode_id>/rate', methods=['POST'])
@login_required
def rate_episode(episode_id):
    conn = None

    rating_value = request.form.get('rating', '').strip()

    if not rating_value.isdigit() or int(rating_value) not in range(1, 6):
        flash("Please select a rating between 1 and 5 stars.", 'error')
        return redirect(request.referrer or url_for('tv_shows_page'))

    rating = int(rating_value)

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """SELECT episode_id FROM User_Episode WHERE username = %s AND episode_id = %s""",
            (session['username'], episode_id)
        )

        if not cursor.fetchone():
            flash("Please mark this episode as watched before rating it.", 'error')
        else:
            cursor.execute(
                """UPDATE User_Episode SET rating = %s WHERE username = %s AND episode_id = %s""",
                (rating, session['username'], episode_id)
            )

            conn.commit()
            flash("Your episode rating has been saved!", 'success')

        cursor.close()

    except mysql.connector.Error as err:
        flash(f"Could not save rating: {err.msg}", 'error')

    finally:
        if conn and conn.is_connected():
            conn.close()

    return redirect(request.referrer or url_for('tv_shows_page'))

# ---List Likes & Unlikes ---
@app.route('/lists/<int:list_id>/like', methods=['POST'])
@login_required
def like_list(list_id):
    me = session['username']
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT 1 FROM List_Like WHERE list_id = %s AND username = %s", (list_id, me))
        already_liked = cursor.fetchone()

        if already_liked:
            cursor.execute("DELETE FROM List_Like WHERE list_id = %s AND username = %s", (list_id, me))
            flash("Unliked list.", "success")
        else:
            cursor.execute("INSERT INTO List_Like (list_id, username) VALUES (%s, %s)", (list_id, me))
            flash("Liked list! ❤️", "success")

        conn.commit()
        cursor.close()
    except mysql.connector.Error as err:
        flash(f"Database error: {err.msg}", "error")
    finally:
        if conn and conn.is_connected():
            conn.close()

    return redirect(url_for('list_detail', list_id=list_id))

# ---List Comments ---
@app.route('/lists/<int:list_id>/comment', methods=['POST'])
@login_required
def comment_list(list_id):
    comment_text = request.form.get('comment', '').strip()
    if not comment_text:
        flash("Comment cannot be empty.", 'error')
        return redirect(url_for('list_detail', list_id=list_id))

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO List_Comment (list_id, username, comment_text) VALUES (%s, %s, %s)",
            (list_id, session['username'], comment_text)
        )
        conn.commit()
        cursor.close()
        flash("Comment posted on list!", 'success')
    except mysql.connector.Error as err:
        flash(f"Could not add comment: {err.msg}", 'error')
    finally:
        if conn and conn.is_connected():
            conn.close()

    return redirect(url_for('list_detail', list_id=list_id))


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
