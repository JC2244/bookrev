import os
import secrets
import sqlite3
from flask import Flask, g, render_template, request, session, redirect
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.exceptions import HTTPException
from security_log import log_event, login_failed

app = Flask(__name__) # Initialize the Flask application
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32) # Load the secret key from an environment variable, or generate a random one so the key is never stored in the code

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
    users = [ # Inserted sample users with hashed passwords (never store plaintext)
        ("admin", "admin@example.com", generate_password_hash("adminpassword"), "admin"),
        ("mckenny", "mckennagrace@example.com", generate_password_hash("sotr"), "user"),
        ("jlaw", "jennifetlawrence@example.com", generate_password_hash("hgmj"), "user")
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
    if len(q) > 100: # Secure by rejecting search text longer then 100 characters
        return "Search must be 100 characters or less", 400
    like = f"%{q}%"
    db = get_db()
    # Search for books where the title or author matches the query, and order the results by title
    books = db.execute(
        "SELECT id, title, author, genre FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY title",
        (like, like)
    ).fetchall()
    return render_template("index.html", books=books, q=q)

@app.route("/login", methods=["GET", "POST"]) # Render the login page
def login():
    """Show the login form and handle user login."""
    if request.method == "GET": # Render the login form for GET requests
        return render_template("login.html")
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    db = get_db()
    user = db.execute( # Find the user by username only and the password is checked against the hash 
        "SELECT id, username, password, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    if user is None or not check_password_hash(user["password"], password): # Same message whether the username or the password is wrong
        login_failed(username, request.remote_addr) # Log the failed login attempt with the username and IP address to keep track of potential security threats
        return render_template("login.html", error="Invalid username or password")
    # Store user information in the session for logged-in users
    session.clear() # Securely clear the session to prevent session fixation attacks
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session["role"] = user["role"]
    log_event("LOGIN_OK", username=user["username"], ip=request.remote_addr) # Log the successful login with the username and IP address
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
    rating = request.form.get("rating", "")
    body = request.form.get("body", "").strip()
    # Securely validate the rating and review body to ensure they meet the required criteria and cant be tampered with
    if rating not in ["1", "2", "3", "4", "5"]: # Validate the rating and review body
        return "Rating must be  a whole number from 1-5", 400
    if len(body) < 1 or len(body) > 1000: # Validate the length of the review body
        return "Review must be between 1 and 1000 characters", 400

    db = get_db()
    db.execute( # Insert the new review into the reviews table with the book_id, user_id, rating, and body
        "INSERT INTO reviews (book_id, user_id, rating, body) VALUES (?, ?, ?, ?)",
        (book_id, session["user_id"], rating, body),
    )
    db.commit()
    log_event("REVIEW_POSTED", user_id=session["user_id"],book_id=book_id) # Log the review posting event with the user_id and book_id to keep track of user activity
    return redirect(f"/book/{book_id}")

@app.errorhandler(Exception) # Handle any unhandled exceptions and return a generic error message
def handle_error(e):
    """Show a generic error message without revealing any internal details"""
    if isinstance(e,HTTPException): # If the error is an HTTPException, return the error message and status code
        return e
    log_event("ERROR", level = "WARNING", error=repr(e), path=request.path) # Log the error with the error message and the path where it occurred to help with debugging and monitoring
    return "Something went wrong", 500

if __name__ == "__main__": # Run the Flask application
    init_db() # Initialize the database when the application starts
    app.run(host="127.0.0.1", port=3000, debug=True)