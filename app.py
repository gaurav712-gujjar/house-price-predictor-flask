from flask import Flask, render_template, request, redirect, url_for, session, flash
import pandas as pd
import joblib
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = "your_secret_key_change_this"   # Change this in production!

model = joblib.load("house.pkl")

FEATURE_COLUMNS = [
    "Location", "Condition",
    "Area", "Bedrooms", "Bathrooms", "Floors", "Age", "Garage", "Pool"
]

USD_TO_INR = 83.5

# ─────────────────────────── DB helpers ─────────────────────────────

def get_connection():
    return pymysql.connect(
        host     = 'localhost',
        user     = 'root',
        password = '----',
        database = 'house'
    )

def save_to_db(data: dict, price_inr: float):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO details
            (Location, `Condition`, Area, Bedrooms, Bathrooms,
             Floors, Age, Garage, Pool, Predicted_Price)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        data["Location"], data["Condition"], data["Area"],
        data["Bedrooms"], data["Bathrooms"], data["Floors"],
        data["Age"], data["Garage"], data["Pool"],
        round(price_inr, 2)
    ))
    conn.commit()
    cursor.close()
    conn.close()

def save_login_log(user_id, email: str, status: str, ip: str):
    """Save every login attempt (success or failed) to login_logs table."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO login_logs (user_id, email, status, ip_address, login_time)
           VALUES (%s, %s, %s, %s, %s)""",
        (user_id, email, status, ip, datetime.now())
    )
    conn.commit()
    cursor.close()
    conn.close()

# ─────────────────────── Login required decorator ───────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

# ───────────────────────────── Auth routes ──────────────────────────

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name     = request.form["name"].strip()
        email    = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        hashed = generate_password_hash(password)
        conn   = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                (name, email, hashed)
            )
            conn.commit()
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except pymysql.err.IntegrityError:
            flash("Email already registered.", "danger")
        finally:
            cursor.close()
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form["email"].strip().lower()
        password = request.form["password"]
        ip       = request.remote_addr   # Capture user's IP address

        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, password FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["user_id"]   = user[0]
            session["user_name"] = user[1]

            # ✅ Log successful login
            save_login_log(user_id=user[0], email=email, status="success", ip=ip)

            flash(f"Welcome back, {user[1]}!", "success")
            return redirect(url_for("index"))
        else:
            # ❌ Log failed login attempt
            user_id = user[0] if user else None
            save_login_log(user_id=user_id, email=email, status="failed", ip=ip)

            flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

# ─────────────────────────── Contact route ──────────────────────────

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name    = request.form["name"].strip()
        email   = request.form["email"].strip()
        subject = request.form["subject"].strip()
        message = request.form["message"].strip()

        if not all([name, email, subject, message]):
            flash("All fields are required.", "danger")
            return render_template("contact.html")

        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO contact_messages (name, email, subject, message) VALUES (%s, %s, %s, %s)",
            (name, email, subject, message)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Your message has been sent! We'll get back to you soon.", "success")
        return redirect(url_for("contact"))

    return render_template("contact.html")

# ─────────────────────────── Main routes ────────────────────────────

@app.route("/")
@login_required
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
@login_required
def predict():
    raw = {
        "Location":  request.form["location"],
        "Condition": request.form["condition"],
        "Area":      int(request.form["area"]),
        "Bedrooms":  int(request.form["bedrooms"]),
        "Bathrooms": int(request.form["bathrooms"]),
        "Floors":    int(request.form["floors"]),
        "Age":       int(request.form["age"]),
        "Garage":    int(request.form["garage"]),
        "Pool":      int(request.form["pool"]),
    }

    input_df  = pd.DataFrame([raw], columns=FEATURE_COLUMNS)
    price_usd = model.predict(input_df)[0]
    price_inr = max(0, price_usd * USD_TO_INR)

    if price_inr >= 10_000_000:
        price_label = f"₹{price_inr / 10_000_000:.2f} Cr"
    elif price_inr >= 100_000:
        price_label = f"₹{price_inr / 100_000:.2f} L"
    else:
        price_label = f"₹{price_inr:,.0f}"

    save_to_db(raw, price_inr)

    return render_template("result.html",
        price_label = price_label,
        price_inr   = f"{price_inr:,.0f}",
        **raw
    )


if __name__ == "__main__":
    app.run(debug=True)