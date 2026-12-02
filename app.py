import os
import sqlite3
import traceback
from flask import Flask, g, render_template, request, session, redirect, jsonify
from werkzeug.exceptions import HTTPException

app = Flask(__name__) # Initialize the Flask application
app.secret_key = "bookrev_secret_key" # Set a secret key for session management

# Define the path to the database file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "bookrev.db")

# Initialize the database
def init_db():
    """Delete the existing database and create a new one with the required tables."""
    if os.path.exists(DATABASE): 
        os.remove(DATABASE) # Delete the old database so every run starts clean

    conn = sqlite3.connect(DATABASE) # Creates a new empty file
    # Create the users, books, and reviews tables if they do not exist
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
    # Insecure passwords are stored in plaintext so anyone who reads the database sees them
    users = [ # Inserted sample users into the users table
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
    conn.commit() # Commit the changes to the database
    conn.close() # Close the database connection

def get_db(): # Get the database connection
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext # Close the database connection after each request
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

@app.route("/")
def index(): # Render the index page with a list of books
    db = get_db()
    books = db.execute(
        "SELECT id, title, author, genre FROM books ORDER BY title"
    ).fetchall()
    return render_template("index.html", books=books)

@app.route("/search") # The search functionality for books based on title or author
def search():
    q = request.args.get("q", "")
    db = get_db()
    # Insecure query construction using string concatenation, which is vulnerable to SQL injection attacks
    query = "SELECT id, title, author, genre FROM books WHERE title LIKE '%" + q + "%' OR author LIKE '%" + q + "%' ORDER BY title"
    books = db.execute(query).fetchall()
    return render_template("index.html", books=books, q=q)

@app.route("/login", methods=["GET", "POST"]) # Render the login page
def login():
    """Show the login form and handle user login."""
    if request.method == "GET": # Render the login form for GET requests
        return render_template("login.html")
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    db = get_db()
    # Insecure query construction using string concatenation, which is vulnerable to SQL injection attacks
    query = "SELECT id, username, role FROM users WHERE username = '" + username + "' AND password = '" + password + "'"
    user = db.execute(query).fetchone()
    if user is None:
        return render_template("login.html", error="Invalid username or password") # Render the login form with an error message if the credentials are invalid
    # Store user information in the session for logged-in users
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["role"] = user["role"]
    return redirect("/")

@app.route("/logout", methods=["POST"]) # Handle user logout by clearing the session and redirecting to the home page
def logout():
    """Log the user out by clearing their session."""
    session.clear()
    return redirect("/")

@app.route("/book/<int:book_id>") # Render the book detail page with reviews
def book_detail(book_id):   
    """Show the details of a specific book and its reviews."""
    db = get_db()
    book = db.execute(# Fetch the book details from the database based on the book_id
        "SELECT id, title, author, genre, description FROM books WHERE id = ?",
        (book_id,),
    ).fetchone()
    if book is None:
        return "Book not found", 404
    reviews = db.execute(# Fetch reviews for the specific book, joining with the users table to get the username of the reviewer
        "SELECT reviews.id, reviews.rating, reviews.body, users.username FROM reviews JOIN users ON reviews.user_id = users.id WHERE reviews.book_id = ?",
        (book_id,),
    ).fetchall()
    return render_template("book_detail.html", book=book, reviews=reviews)

@app.route("/book/<int:book_id>/reviews", methods=["POST"]) # Handle the submission of a new review for a book
def add_review(book_id):
    """Add a new review by a logged in user for a specific book."""
    if not session.get("user_id"): # Check if the user is logged in if not, redirect to the login page
        return redirect("/login")
    rating = request.form.get("rating")
    body = request.form.get("body")

    db = get_db()
    db.execute( # Insert the new review into the reviews table with the book_id, user_id, rating, and body
        "INSERT INTO reviews (book_id, user_id, rating, body) VALUES (?, ?, ?, ?)",
        (book_id, session["user_id"], rating, body),
    )
    db.commit()
    return redirect(f"/book/{book_id}")

@app.route("/api/users") # Insecure API endpoint with no login or admin check, exposes every user's email and password in plaintext
def api_users():
    """Return all user as JSON including their email and password in plaintext"""
    db = get_db()
    users = db.execute("SELECT id, username, email, password, role FROM users").fetchall()
    return jsonify([dict(user) for user in users])

@app.errorhandler(Exception) # Insecure error handling that exposes the full stack trace to the user
def handle_exception(e):
    """Show any unexpected error with its full stack trace"""
    if isinstance(e, HTTPException): # If the exception is an HTTPException return it as is
        return e 
    return "<h1>Internal Server Error</h1><pre>" + "".join(traceback.format_exception(e)) + "</pre>", 500
if __name__ == "__main__": # Run the Flask application
    init_db() # Initialize the database when the application starts
    app.run(host="127.0.0.1", port=3000, debug=True)