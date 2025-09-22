from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Needed for session & flash messages

# -----------------------------
# DATABASE SETUP
# -----------------------------
DB_NAME = "users.db"

def init_db():
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('''CREATE TABLE users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL
                    )''')
        conn.commit()
        conn.close()
        print("✅ Database created successfully!")

init_db()

# -----------------------------
# ROUTES
# -----------------------------
@app.route("/")
def home():
    if "username" in session:
        return render_template("home.html", user=session["username"])
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["username"] = username
            flash("🎉 Login successful! Welcome back.", "success")
            return redirect(url_for("home"))
        else:
            flash("❌ Invalid username or password!", "danger")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        try:
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            conn.close()
            flash("✅ Account created successfully! Please login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("⚠️ Username already exists. Try a different one.", "warning")

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("👋 You have been logged out.", "info")
    return redirect(url_for("login"))

# -----------------------------
# HTTPS RUNNER
# -----------------------------
if __name__ == "__main__":
    # For HTTPS (self-signed certs)
    if os.path.exists("cert.pem") and os.path.exists("key.pem"):
        app.run(ssl_context=("cert.pem", "key.pem"), debug=True)
    else:
        print("⚠️ SSL certificates not found. Running on HTTP.")
        app.run(debug=True)
