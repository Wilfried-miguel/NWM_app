from flask import Blueprint, render_template, request, redirect, url_for, flash
from services.auth_service import login_user, logout_user, is_logged_in

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if is_logged_in():
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        success, msg = login_user(username, password)
        if success:
            return redirect(url_for("dashboard.index"))
        flash(msg, "danger")
    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    logout_user()
    flash("Vous avez été déconnecté.", "info")
    return redirect(url_for("auth.login"))
