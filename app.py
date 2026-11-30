import os
import sqlite3
from flask import Flask, g

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "bookrev.db")

def init_db():
    """Delete the existing database and create a new one with the required tables."""
    if os.path.exists(DATABASE):
        os.remove(DATABASE)

    conn = sqlite3.connect(DATABASE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            genre TEXT NOT NULL,
            description TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            body TEXT NOT NULL,
            FOREIGN KEY (book_id) REFERENCES books(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    users = [
        ("admin", "admin@example.com", "adminpassword", "admin"),
        ("mckenny", "mckennagrace@example.com", "sotr", "user"),
        ("jlaw", "jennifetlawrence@example.com", "hgmj", "user")
    ]
    conn.executemany(
        "INSERT OR IGNORE INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
        users
    )
    books = [
        ("The Hunger Games", "Suzanne Collins", "Dystopian",
         "Katniss volunteers in her sister's place in a televised fight to the death."),
        ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", "Fantasy",
         "An orphaned boy discovers he is a wizard and starts school at Hogwarts."),
        ("The Deal (Off-Campus #1)", "Elle Kennedy", "Romance",
         "A college hockey star and a music student strike a deal that turns into more."),
        ("It Ends with Us", "Colleen Hoover", "Romance",
         "Lily falls for a neurosurgeon, but old wounds and new warning signs collide."),
        ("A Good Girl's Guide to Murder", "Holly Jackson", "Mystery",
         "A student reopens a closed murder case for her school project."),
        ("The Fault in Our Stars", "John Green", "Young Adult",
         "Two teenagers meet at a cancer support group and fall in love."),
    ]
    conn.executemany(
        "INSERT OR IGNORE INTO books (title, author, genre, description) VALUES (?, ?, ?, ?)",
        books
    )
    reviews = [
        (1, 1, 5, "An amazing book!"),
        (2, 2, 4, "Great story and characters."),
        (3, 3, 5, "Couldn't put it down!"),
    ]
    conn.executemany(
        "INSERT OR IGNORE INTO reviews (book_id, user_id, rating, body) VALUES (?, ?, ?, ?)",
        reviews
    )
    conn.commit()
    conn.close()

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

@app.route("/")
def index():
    return "<h1>BookRev – It works!</h1>"


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=3000, debug=True)