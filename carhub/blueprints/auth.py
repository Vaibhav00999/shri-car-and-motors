from urllib.parse import urlsplit

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from ..extensions import db
from ..models import Role, User
from ..security import login_required, roles_required


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email, is_active=True).first()

        if not user or not user.check_password(password):
            flash("Invalid email or password.", "error")
            return render_template("auth/login.html")

        session.clear()
        session["user_id"] = user.id
        flash(f"Welcome back, {user.name}.", "success")
        return redirect(_safe_next_url())

    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/users/create", methods=["POST"])
@login_required
@roles_required("admin")
def create_user():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "").strip()
    role = request.form.get("role", "customer").strip()

    if not all([name, email, password]):
        flash("Name, email and password are required.", "error")
        return redirect(url_for("dashboard.index"))
    if role not in {item.value for item in Role}:
        flash("Invalid user role.", "error")
        return redirect(url_for("dashboard.index"))
    if len(password) < 8:
        flash("Password must be at least 8 characters.", "error")
        return redirect(url_for("dashboard.index"))

    if User.query.filter_by(email=email).first():
        flash("A user with this email already exists.", "error")
        return redirect(url_for("dashboard.index"))

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    flash("User account created.", "success")
    return redirect(url_for("dashboard.index"))


def _safe_next_url() -> str:
    next_url = request.args.get("next")
    if next_url and next_url.startswith("/") and not urlsplit(next_url).netloc:
        return next_url
    return url_for("dashboard.index")
