DBMSMINI - Event Management System (Flask + MySQL)

This is a simple Flask-based event management system with MySQL database integration. Users can register, login, and submit event forms (AI, Music, Tech, Food, Flight, Hotel, Car). Admin can view all registrations in a DBMS-like page.

1. Requirements

Python 3.11+

MySQL Server installed and running

Git (optional, for version control)

Virtual Environment (recommended)

2. Setup MySQL Database

Open MySQL Workbench or Command Line.

Create a new database:

CREATE DATABASE events_db;

Make sure you have a MySQL username and password ready (default is usually root with your chosen password).

3. Clone or Copy Project

Copy the project folder DBMSMINI to your desktop or any folder you like.
For example:

C:\Users\YOUR_USERNAME\OneDrive\Desktop\DBMSMINI
4. Create .env file (Database config)

Inside DBMSMINI folder, create a file named .env with these contents:

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=events_db

Replace YOUR_MYSQL_PASSWORD with your actual MySQL password.

5. Create Virtual Environment

Open Command Prompt and navigate to your project folder:

cd "C:\Users\YOUR_USERNAME\OneDrive\Desktop\DBMSMINI"

Create virtual environment:

python -m venv venv

Activate virtual environment:

venv\Scripts\activate

You should see (venv) in your prompt.

6. Install Required Packages
pip install -r requirements.txt

If requirements.txt is missing, install manually:

pip install flask mysql-connector-python python-dotenv
7. Run the Flask App
python app.py

Flask will start on http://127.0.0.1:5000/

Open this URL in your browser.

8. How to Use

Open the app in browser.

Register a new user.

Login with your credentials.

Go to Home → submit any event form (AI, Music, Tech, Food, Flight, Hotel, Car).

Admin can view all registrations at /dbms.

Forms are saved in MySQL database.

9. Notes

Make sure MySQL server is running before starting the Flask app.

All database credentials are stored in .env (do not share).

If you add new form fields, make sure the registrations.details JSON column can handle them.

Static files like CSS should be in /static and templates in /templates.

10. Useful Commands

Activate venv:

venv\Scripts\activate

Deactivate venv:

deactivate

Stop Flask server: Press CTRL + C
