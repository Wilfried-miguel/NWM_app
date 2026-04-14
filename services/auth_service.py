from models.user import User
from models.user_session import UserSession
from flask import session


def register_user(username, email, password, role="user"):
    if User.find_by_username(username):
        return False, "Ce nom d'utilisateur est déjà pris."
    success = User.create(username, email, password, role)
    if success:
        return True, "Compte créé avec succès."
    return False, "Erreur lors de la création du compte."


def login_user(username, password):
    user = User.find_by_username(username)
    if not user or not user.check_password(password):
        return False, "Nom d'utilisateur ou mot de passe incorrect."

    # Fermer toute session ouverte précédente (crash ou fermeture sans logout)
    UserSession.close_open_sessions(user.id)

    # Ouvrir une nouvelle session
    session_id = UserSession.open_session(user.id)

    session["user_id"] = user.id
    session["username"] = user.username
    session["role"] = user.role
    session["session_id"] = session_id
    return True, "Connexion réussie."


def logout_user():
    session_id = session.get("session_id")
    if session_id:
        UserSession.close_session(session_id)
    session.clear()


def get_current_user():
    user_id = session.get("user_id")
    if user_id:
        return User.find_by_id(user_id)
    return None


def is_logged_in():
    return "user_id" in session


def is_admin():
    return session.get("role") == "admin"
