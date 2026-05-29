from flask import Flask, request, redirect, session, url_for, render_template_string
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "super_secret_key"

# Database Connection
conn = sqlite3.connect("database.db", check_same_thread=False)
cursor = conn.cursor()

# Create Users Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

conn.commit()

# HTML Templates

register_page = """
<h2>User Registration</h2>

<form method="POST">

Username:
<input type="text" name="username"><br><br>

Password:
<input type="password" name="password"><br><br>

<input type="submit" value="Register">

</form>

<a href='/login'>Login Here</a>

<p>{{message}}</p>
"""

login_page = """
<h2>User Login</h2>

<form method="POST">

Username:
<input type="text" name="username"><br><br>

Password:
<input type="password" name="password"><br><br>

<input type="submit" value="Login">

</form>

<a href='/register'>Register Here</a>

<p>{{message}}</p>
"""

dashboard_page = """
<h2>Welcome {{username}}</h2>

<p>Login Successful</p>

<a href='/logout'>Logout</a>
"""

# Home Route
@app.route("/")
def home():

    if "user" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))

# Register Route
@app.route("/register", methods=["GET", "POST"])
def register():

    message = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # Input Validation
        if len(username) < 3:
            message = "Username must contain at least 3 characters"

        elif len(password) < 5:
            message = "Password must contain at least 5 characters"

        else:

            # Password Hashing
            hashed_password = generate_password_hash(password)

            try:

                # SQL Injection Protection
                cursor.execute(
                    "INSERT INTO users(username, password) VALUES(?, ?)",
                    (username, hashed_password)
                )

                conn.commit()

                message = "Registration Successful"

            except:
                message = "Username already exists"

    return render_template_string(register_page, message=message)

# Login Route
@app.route("/login", methods=["GET", "POST"])
def login():

    message = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # SQL Injection Protected Query
        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        user = cursor.fetchone()

        if user:

            stored_password = user[2]

            # Verify Password
            if check_password_hash(stored_password, password):

                # Session Management
                session["user"] = username

                return redirect(url_for("dashboard"))

            else:
                message = "Incorrect Password"

        else:
            message = "User Not Found"

    return render_template_string(login_page, message=message)

# Dashboard Route
@app.route("/dashboard")
def dashboard():

    if "user" in session:

        return render_template_string(
            dashboard_page,
            username=session["user"]
        )

    return redirect(url_for("login"))

# Logout Route
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect(url_for("login"))

# Run Application
if __name__ == "__main__":

    app.run(debug=True)