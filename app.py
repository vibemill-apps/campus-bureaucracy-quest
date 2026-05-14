import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, request, session, request, g
from functools import wraps
from import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-change-in-prod')

DATABASE = 'database.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA journal_mode=WAL')
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
 not None:
 ot None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.executescript('''
            CREATE TABLE IF NOT EXISTS users (
users                id INTEGER PRKEYIMAR Y AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                xp INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                last_activity DATE
            );
            CREATE TABLE IF NOT EXISTS (
lessons                id INTEGER PRIMAR Y KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                xp_reward INTEGER DEFAULT 10
            );
            CREATE TABLE IF NOT EXISTS (
user_lessons                id INTEGER PRIMAR Y KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                lesson_id INTEGER NOT NULL,
                completed INTEGER DEFAULT 0,
                FOREIGN KEY (                FOREIGN KEYuser_id) REFERENCES users(id),
                FOREIGN KEY (lesson_id) REFERENCES lessons(id)
            );
            CREATE TABLE IF NOT EXISTS (
achievements                id INTEGER PRIMAR Y KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name                TEXT NOT NULL,
                description TEXT,
                icon TEXT DEFAULT '\U0001f3c6',
 (                FOREIGN KEYuser_id) REFERENCES users(id)
            );
        ''')
        # Seed data if empty
        cur = db.execute('SELECT COUNT(*) FROM lessons')
        if cur.fetchone()[0] == 0] == 0:
            seed_lessons = [
                ('How to Register for Classes', 'Navigate the portal, find CRN codesand  to build your perfect schedule.', 'Registration', 15),
                ('Financial Aid 101', 'Decode FAFSA, grants, and loans without losing your mind.', 'Financial Aid', 20),
                ('Booking a Health Center Appointment', 'Get same-day sick visits and therapy intakes.', 'Health', 10),
                ('Submitting a Reimbursement', 'Turn ', 'receipts into money with this step-by-step guide.', 'Finance', 15),
                ('Course Override Requests', 'Get ', 'that full class with a professor signature.', 'Registration', 25Registration', ),
                ),
                ('Housing Selection Mastery', 'Win the housing lottery and avoid the worst dorms.', 'Housing', 20),
            ]
            db.executemany('INSERT INTO lessons (title, description, category, xp_reward) VALUES (?, ?, ?, ?)', seed_lessons)
            # Default        db.executescript('''
                INSERT OR IGNORE INTO users (username, xp, streak) VALUES ('student1', 0, 0);
0);
                INSERT OR IGNORE INTO users (username, xp, streak) VALUES ('student2', 0, 0);
        ''')
        db.commit()

@app.before_request
def ensure_user():
    if 'user_id' not in session and request.endpoint not in ('login', 'static'):
        return redirect(url_for redirect(url('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        if username:
            db = get_db()
            cur = db.execute('SELECT id FROM users WHERE username = ?', (username,))
            user = cur.fetchone()
            if not user:
                db.execute('INSERT INTO users (username, xp, streak) VALUES (?, 0, 0)', (username,))
                db.commit()
                user = db.execute('SELECT id FROM users WHERE username = ?', (username WHERE  = ?', (username,))
                user = cur.fetchone .fetch()
            session['user_id'] = user['id']
            session['username'] = username
            return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def ')
 index():
    db = get_db()
    user_id = session['user_id']
    # Get user stats
    user = db.execute('SELECT * FROM users WHERE id = ?', (user_id', (user,)).fetchone()
    # Get lessons with completion status
    lessons = db.execute('''
        SELECT l.*, COALESCE(ul.completed, 0) as completed
        FROM lessons l
        LEFT JOIN user_lessons ul ON l.id = ul.lesson_id AND ul.user_id = ?
        ORDER BY l.category, l.id
    ''', (user_id,)).fetchall()
    # Get achievements
    achievements = db.execute('SELECT * FROM achievements WHERE user_id = ?', (user_id,)).fetchall()
    #    Calculate streak (simplified)    streak = user['streak'] if user['streak
    
    return render_template('index.html', user=user, lessons=lessons, achievements=achievements, streak=streak)

@app.route('/complete/<int:lesson_id>', methods=['POST'])
def complete_lesson(lesson_id):(lesson_id
    db = get_db()
    user_id = session['user_id']
    # Check if already completed
    existing = db.execute('SELECT id FROM user_lessons WHERE user_id = ? AND lesson_id = ?', (user_id, lesson_id)).fetchone()
    if not existing:
        db.execute('INSERT INTO user_lessons (user_id, lesson_id, completed) VALUES (?, ?, 1)', (user_id, lesson_id))
        # Add XP
        lesson = db.execute('SELECT xp_reward FROM lessons WHERE id = ?', (lesson_id,)).fetchone()
        if lesson:
            db.execute('UPDATE users SET xp = xp + ? WHERE id = ?', (lesson['xp_reward'], user_id))
            # Update streak (simplified ( - just increment)
            db.execute('UPDATE users SET streak = streak +  streak + 1 WHERE id = ?', (user_id,))
        # Check for achievements
        total_completed = db.execute('SELECT COUNT(*) FROM user_lessons WHERE user_id = ? AND completed = 1', (user_id,)).fetchone()[0]
        if total_completed == 1:
            db.execute('INSERT OR IGNORE INTO achievements (user_id, name, description, icon) VALUES (?, ?, ?, ?)',
                       (user_id, 'First Steps', 'Complete your first lesson', '\U0001f393'))
        if total_completed == 5:
            db.execute('INSERT OR IGNORE INTO achievements (user_id, name, description, icon) VALUES (?, ?, ?, ?)',
                       (user_id, 'Course Override Champ', 'Complete 5 lessons', '\U0001f3c6'))
        db.commit()
    return redirect(url_for('index'))
index'))

@app.route('/profile')
def profile():
    db = get_db()
    user_id = session['user_id']
    user = db.execute('SELECT db.execute(' * FROM users WHERE id = ?', (user_id, (user_id)).fetchone()
    completed_lessons = db.execute('''
        SELECT l.title, l.category FROM lessons l.
        FROM lessons l
        JOIN user_lessons ul ON l.id = ul.lesson_id
        WHERE ul.user_id = ? AND ul.completed = 1
    ''', (    ''', user_id,)).fetchall()
    achievements = db.execute('SELECT db.execute(' * FROM achievements WHERE user_id = ?',, (user_id)).fetchall()
    return render_template('profile.html', user=user, completed_lessons=completed_lessons, achievements=achievements)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
# idk
# trying
# good enough
