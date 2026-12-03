# BookRev
BookRev is a small book review web application 
Users can browse and search books, log in, and post reviews.
The project compares vulnerable and secure versions of the same application.

## Secure branch
This branch fixes every vulnerability in the insecure branch and adds security logging and monitoring.

|Vulnerability (insecure branch) | Mitigation (this branch) |
|---|---|
|SQL injection (login bypass and UNION search) | Parameterised queries with ? placeholders |
|Reflected and stored XSS | Jinja2 automatic output escaping (no "\|safe") |
|DOM-based XSS | textContent instead of innerHTML in static/main.js |
|Plaintext passwords | Salted scrypt hashes (generate_password_hash / check_password_hash) |
|/api/users exposing emails and passwords | Route removed |
|Stack traces shown to users | Generic "Something went wrong" error handler |

Other security measures:
- Server-side input validation: search up to 100 characters, rating 1 to 5, review 1 to 1000 characters
- The session is cleared at login to prevent session fixation

## Security logging and monitoring
Security events are written to logs/security.log (created automatically, never pushed to GitHub):
- LOGIN_OK, LOGIN_FAIL, REVIEW_POSTED and ERROR
- ALERT (WARNING level) after 5 failed logins for the same username, also printed in the server console
- To test the alert, log in with a wrong password 5 times, then check the terminal and logs/security.log.

## Branches
|Branch | Purpose |
|---|---|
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
- git checkout insecure
- git checkout secure
- git checkout main
- Stop the server before switching, then run python app.py again

## Test accounts
|Username | Password | Role 
|---|---|---|
|admin | adminpassword | admin 
|mckenny | sotr | user 
|jlaw | hgmj | user 

## Project structure
- app.py : Flask application: routes and database setup
- requirements.txt : Python dependencies
- templates/ : HTML templates (Jinja2)
- static/main.js : Client-side JavaScript
- static/style.css : Stylesheet
- security_log.py : Security logging and failed-login alerting (secure branch only)
- logs/ : Security log file, created when the app runs (ignored by Git)
