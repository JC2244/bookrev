# BookRev
BookRev is a small book review web application 
Users can browse and search books, log in, and post reviews.
The project compares vulnerable and secure versions of the same application.

## WARNING: Insecure branch
This branch is deliberately vulnerable 
Do not deploy it, do not expose it to the internet and do not use real passwords.
Run it only on your own machine (127.0.0.1)

|Vulnerability | Where | Test |
|---|---|---|
|SQL injection (login bypass) | app.py login route | Username admin' --, any password 
|SQL injection (data theft) | app.py search route | Search ' UNION SELECT id, username, email, password FROM users --
|Reflected XSS | templates/index.html (q\|safe) | `/search?q=<script>alert(1)</script>`
|Stored XSS | templates/book_detail.html (r['body']\|safe) | Post the review `<script>alert('stored')</script>`
|DOM-based XSS | static/main.js (innerHTML) | `/search?q=<img src=x onerror=alert("dom")>`
|Plaintext passwords | app.py seed data | Open bookrev.db and view the users table 
|Sensitive data exposure / broken access control | app.py /api/users | Open /api/users while logged out 
|Stack trace disclosure | app.py error handler | Search Girl's 

## Branches
|Branch | Purpose |

|main | The working application (baseline) 
|insecure | Deliberately vulnerable version: SQL injection, reflected/stored/DOM-based XSS, sensitive data exposure 
|secure | Hardened version with mitigations, logging and monitoring 

## Requirements
- Python 3.10 or newer
- Git

## Installation
1. Clone the repository:
   git clone https://github.com/JC2244/bookrev.git
   cd bookrev
   
2. Create a virtual environment:
   python -m venv venv
   
3. Activate it (Windows PowerShell):  
   venv\Scripts\activate 
   If you get "running scripts is disabled", run this once and try again:
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

4. Install the dependencies:
   pip install -r requirements.txt
  

## Running the application
python app.py

Then open http://127.0.0.1:3000 in a browser

## Switching branches
TBD
git checkout insecure
git checkout secure
git checkout main
Stop the server before switching, then run python app.py again

## Test accounts
|Username | Password | Role 
|admin | adminpassword | admin 
|mckenny | sotr | user 
|jlaw | hgmj | user 

## Project structure
app.py : Flask application: routes and database setup
requirements.txt : Python dependencies
templates/ : HTML templates (Jinja2)
static/main.js : Client-side JavaScript
static/style.css : Stylesheet
