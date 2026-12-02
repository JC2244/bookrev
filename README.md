# BookRev
BookRev is a small book review web application 
Users can browse and search books, log in, and post reviews.
The project compares vulnerable and secure versions of the same application.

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
