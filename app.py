from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3, os

app = Flask(__name__)

DB_FILE = "orders.db"

# ---------- DATABASE ----------
def init_db():
    # Create a fresh DB if not exists, with new address columns
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT,
            last_name TEXT,
            mobile TEXT,
            street TEXT,
            city TEXT,
            state TEXT,
            pincode TEXT,
            quantity INTEGER
        )
    """)
    conn.commit()
    conn.close()

init_db()

# Helper to open connection
def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# ---------- ROUTES ----------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/order", methods=["POST"])
def order():
    try:
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        mobile = request.form.get("mobile", "").strip()
        street = request.form.get("street", "").strip()
        city = request.form.get("city", "").strip()
        state = request.form.get("state", "").strip()
        pincode = request.form.get("pincode", "").strip()
        quantity = request.form.get("quantity", "").strip()

        # Basic validation (can expand later)
        if not (first_name and last_name and mobile and street and city and pincode and quantity):
            return "Please fill all required fields.", 400

        conn = get_db()
        c = conn.cursor()
        c.execute("""
            INSERT INTO orders (first_name, last_name, mobile, street, city, state, pincode, quantity)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (first_name, last_name, mobile, street, city, state, pincode, quantity))
        conn.commit()
        conn.close()
        return redirect(url_for("thanks"))
    except Exception as e:
        return f"Error while saving order: {e}", 500

@app.route("/thanks")
def thanks():
    return render_template("thanks.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == "admin" and password == "1234":
            return redirect(url_for("admin"))
        return "Invalid credentials!", 401
    return render_template("login.html")

@app.route("/admin")
def admin():
    return render_template("admin.html")

@app.route("/orders")
def get_orders():
    conn = get_db()
    c = conn.cursor()
    data = c.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    conn.close()
    results = []
    for row in data:
        full_address = ", ".join([row["street"] or "", row["city"] or "", row["state"] or "", row["pincode"] or ""]).strip(", ").strip()
        results.append({
            "id": row["id"],
            "first_name": row["first_name"],
            "last_name": row["last_name"],
            "mobile": row["mobile"],
            "street": row["street"],
            "city": row["city"],
            "state": row["state"],
            "pincode": row["pincode"],
            "full_address": full_address,
            "quantity": row["quantity"]
        })
    return jsonify(results)

@app.route("/delete/<int:order_id>", methods=["POST"])
def delete_order(order_id):
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM orders WHERE id=?", (order_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

if __name__ == "__main__":
    # Development server; for production use gunicorn (your Dockerfile already used gunicorn)
    app.run(host="0.0.0.0", port=5000)

