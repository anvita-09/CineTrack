from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # required for session login


def init_db():
    if not os.path.exists('cine.db'):
        conn = sqlite3.connect('cine.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE,
                        email TEXT,
                        password TEXT
                    )''')
        c.execute('''CREATE TABLE watchlist (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        movie_name TEXT,
                        status TEXT
                    )''')
        conn.commit()
        conn.close()

init_db()



@app.route('/')
def home():
    return render_template('index.html')

@app.route('/movies')
def movies():
    return render_template('movies.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        conn = sqlite3.connect('cine.db')
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                      (username, email, password))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except:
            conn.close()
            return "Username already exists!"
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('cine.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect(url_for('movies'))
        else:
            return "Invalid username or password!"
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/watchlist')
def watchlist():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = sqlite3.connect('cine.db')
    c = conn.cursor()
    c.execute("SELECT movie_name, status FROM watchlist WHERE user_id=?", (session['user_id'],))
    movies = c.fetchall()
    conn.close()
    return render_template('watchlist.html', movies=movies, username=session['username'])

@app.route('/add/<movie>')
def add_to_watchlist(movie):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = sqlite3.connect('cine.db')
    c = conn.cursor()
    c.execute("INSERT INTO watchlist (user_id, movie_name, status) VALUES (?, ?, ?)",
              (session['user_id'], movie, 'Not Watched'))
    conn.commit()
    conn.close()
    return redirect(url_for('watchlist'))

@app.route('/mark_watched/<movie>')
def mark_watched(movie):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = sqlite3.connect('cine.db')
    c = conn.cursor()
    c.execute("UPDATE watchlist SET status='Watched' WHERE user_id=? AND movie_name=?",
              (session['user_id'], movie))
    conn.commit()
    conn.close()
    return redirect(url_for('watchlist'))

@app.route('/remove/<movie>')
def remove_movie(movie):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = sqlite3.connect('cine.db')
    c = conn.cursor()
    c.execute("DELETE FROM watchlist WHERE user_id=? AND movie_name=?",
              (session['user_id'], movie))
    conn.commit()
    conn.close()
    return redirect(url_for('watchlist'))


if __name__ == '__main__':
    app.run(debug=True)
