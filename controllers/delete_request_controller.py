from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from controllers.decorators import admin_required, roles_required
from services.delete_request_service import (
    request_deletion, get_all_requests, get_pending_requests,
    approve_request, reject_request
)

delete_request_bp = Blueprint("delete_requests", __name__, url_prefix="/delete-requests")


@delete_request_bp.route("/")
@admin_required
def index():
    requests_list = get_all_requests()
    return render_template("delete_requests/index.html", requests=requests_list)


@delete_request_bp.route("/approve/<int:request_id>", methods=["POST"])
@admin_required
def approve(request_id):
    success, msg = approve_request(request_id, session["user_id"])
    flash(msg, "success" if success else "danger")
    return redirect(url_for("delete_requests.index"))


@delete_request_bp.route("/reject/<int:request_id>", methods=["POST"])
@admin_required
def reject(request_id):
    success, msg = reject_request(request_id, session["user_id"])
    flash(msg, "success" if success else "danger")
    return redirect(url_for("delete_requests.index"))
