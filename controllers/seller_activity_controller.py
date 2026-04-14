from flask import Blueprint, render_template, request, session as flask_session
from controllers.decorators import admin_required
from services.seller_activity_service import (
    get_sellers_summary, get_all_sessions,
    get_sessions_for_seller, get_sales_during_session
)
from models.user import User

seller_activity_bp = Blueprint("seller_activity", __name__, url_prefix="/admin/sellers")


@seller_activity_bp.route("/")
@admin_required
def index():
    summary = get_sellers_summary()
    return render_template("admin/sellers_summary.html", summary=summary)


@seller_activity_bp.route("/sessions")
@admin_required
def all_sessions():
    sessions = get_all_sessions()
    sellers = User.get_all_by_role("seller")
    seller_id = request.args.get("seller_id", "")
    if seller_id:
        from models.user_session import UserSession
        sessions = UserSession.get_sessions_for_seller(int(seller_id))
    return render_template("admin/seller_sessions.html",
                           sessions=sessions, sellers=sellers,
                           selected_seller=seller_id)


@seller_activity_bp.route("/sessions/<int:session_id>/sales")
@admin_required
def session_sales(session_id):
    from database.db import get_db
    conn = get_db()
    sess = conn.execute(
        "SELECT us.*, u.username FROM user_sessions us JOIN users u ON us.user_id = u.id WHERE us.id = ?",
        (session_id,)
    ).fetchone()
    conn.close()
    if not sess:
        from flask import flash, redirect, url_for
        flash("Session introuvable.", "danger")
        return redirect(url_for("seller_activity.all_sessions"))
    sales = get_sales_during_session(sess["user_id"], sess["login_at"], sess["logout_at"])
    return render_template("admin/session_sales.html", sess=sess, sales=sales)
