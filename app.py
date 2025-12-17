from flask import Flask, render_template, request, redirect, url_for, session
from functools import wraps

app = Flask(__name__)
app.secret_key = "yt_flux_secret_key"

# =====================
# ADMIN CONFIG
# =====================
ADMIN_EMAIL = "kaziabdulaziz49@gmail.com"

# =====================
# PRODUCTS (NO IMAGE)
# =====================
products = [
    {
        "title": "YouTube Growth Course",
        "desc": "Grow your YouTube channel in 60 days",
        "link": "https://youtu.be/o5Ts_P3MNew"
    }
]

# =====================
# STORAGE (TEMP)
# =====================
clicks = {}
orders = {}

# =====================
# LOGIN REQUIRED
# =====================
def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrap

# =====================
# LOGIN
# =====================
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        if not email:
            return "Email required"

        session["user"] = email
        return redirect(url_for("dashboard"))

    return render_template("login.html")

# =====================
# LOGOUT
# =====================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# =====================
# DASHBOARD
# =====================
@app.route("/dashboard")
@login_required
def dashboard():
    email = session["user"]
    is_admin = email == ADMIN_EMAIL

    total_clicks = sum(clicks.values())
    total_orders = len(orders)

    return render_template(
        "dashboard.html",
        user={"email": email},
        is_admin=is_admin,
        products=products,
        total_clicks=total_clicks,
        total_orders=total_orders
    )

# =====================
# ADD PRODUCT PAGE (ADMIN)
# =====================
@app.route("/add-product-page")
@login_required
def add_product_page():
    if session["user"] != ADMIN_EMAIL:
        return "Access Denied", 403
    return render_template("add_product.html")

# =====================
# ADD PRODUCT (ADMIN) — NO IMAGE
# =====================
@app.route("/add-product", methods=["POST"])
@login_required
def add_product():
    if session["user"] != ADMIN_EMAIL:
        return "Access Denied", 403

    title = request.form.get("title")
    desc = request.form.get("desc")
    link = request.form.get("link")

    products.append({
        "title": title,
        "desc": desc,
        "link": link
    })

    return redirect(url_for("dashboard"))

# =====================
# DELETE PRODUCT (ADMIN)
# =====================
@app.route("/delete_product/<int:pid>")
@login_required
def delete_product(pid):
    if session["user"] != ADMIN_EMAIL:
        return "Access Denied", 403

    if 0 <= pid < len(products):
        products.pop(pid)

    return redirect(url_for("dashboard"))

# =====================
# BUYERS PAGE (ADMIN)
# =====================
@app.route("/buyers")
@login_required
def buyers():
    if session["user"] != ADMIN_EMAIL:
        return "Access Denied", 403
    return render_template("buyers.html", orders=orders)

# =====================
# TRACK CLICK
# =====================
@app.route("/track_click/<int:pid>")
def track_click(pid):
    clicks[pid] = clicks.get(pid, 0) + 1
    return redirect(products[pid]["link"])

# =====================
# RUN (ONLY ONCE)
# =====================
if __name__ == "__main__":
    app.run(debug=True)
