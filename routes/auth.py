
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.user import User
from models.wallet import Wallet
from extensions import db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 8:
            flash(
                "Enter valid details. Password must be at least 8 characters.",
                "error"
            )
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "error")
            return redirect(url_for("auth.register"))

        try:
            user = User(name=name, email=email)
            user.set_password(password)

            wallet = Wallet(user=user)

            db.session.add(user)
            db.session.add(wallet)
            db.session.commit()

            flash("Account created successfully. Please login.", "success")
            return redirect(url_for("auth.login"))

        except Exception:
            db.session.rollback()
            flash("Registration failed. Please try again.", "error")

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            session.clear()
            session["user_id"] = user.id

            return redirect(url_for("dashboard.dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()

    flash("Logged out successfully.", "success")

    return redirect(url_for("auth.login"))
