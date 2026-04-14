from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from controllers.decorators import admin_required
from models.user import User
from services.auth_service import register_user

user_bp = Blueprint("users", __name__, url_prefix="/admin/users")


@user_bp.route("/")
@admin_required
def index():
    users = User.get_all()
    return render_template("admin/users/index.html", users=users)


@user_bp.route("/add", methods=["GET", "POST"])
@admin_required
def add():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        role = request.form.get("role", "seller")
        if not username or not email or not password:
            flash("Tous les champs obligatoires doivent être remplis.", "danger")
        elif password != confirm:
            flash("Les mots de passe ne correspondent pas.", "danger")
        else:
            success, msg = register_user(username, email, password, role)
            flash(msg, "success" if success else "danger")
            if success:
                return redirect(url_for("users.index"))
    return render_template("admin/users/add.html")


@user_bp.route("/edit/<int:user_id>", methods=["GET", "POST"])
@admin_required
def edit(user_id):
    if user_id == session["user_id"]:
        flash("Vous ne pouvez pas modifier votre propre compte ici.", "warning")
        return redirect(url_for("users.index"))
    user = User.find_by_id(user_id)
    if not user:
        flash("Utilisateur introuvable.", "danger")
        return redirect(url_for("users.index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        role = request.form.get("role", "seller")
        password = request.form.get("password", "").strip()
        confirm = request.form.get("confirm_password", "").strip()
        if not username or not email:
            flash("Le nom d'utilisateur et l'email sont obligatoires.", "danger")
        elif password and password != confirm:
            flash("Les mots de passe ne correspondent pas.", "danger")
        else:
            success = User.update(user_id, username, email, role, password or None)
            flash("Utilisateur modifié avec succès." if success else "Erreur lors de la modification.",
                  "success" if success else "danger")
            if success:
                return redirect(url_for("users.index"))
    return render_template("admin/users/edit.html", user=user)


@user_bp.route("/delete/<int:user_id>", methods=["POST"])
@admin_required
def delete(user_id):
    if user_id == session["user_id"]:
        flash("Vous ne pouvez pas supprimer votre propre compte.", "danger")
        return redirect(url_for("users.index"))
    user = User.find_by_id(user_id)
    if user:
        User.delete(user_id)
        flash(f"Utilisateur « {user.username} » supprimé.", "success")
    else:
        flash("Utilisateur introuvable.", "danger")
    return redirect(url_for("users.index"))
