from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from controllers.decorators import roles_required
from services.supplier_payment_service import (
    pay_order, get_all_payments, get_manager_activity, get_payment_stats
)
from models.supplier_order import SupplierOrder

payment_bp = Blueprint("payments", __name__, url_prefix="/payments")


@payment_bp.route("/")
@roles_required("admin", "stock_manager")
def index():
    payments = get_all_payments()
    stats = get_payment_stats()
    return render_template("suppliers/payments.html", payments=payments, stats=stats)


@payment_bp.route("/pay/<int:order_id>", methods=["GET", "POST"])
@roles_required("admin", "stock_manager")
def pay(order_id):
    order = SupplierOrder.find_by_id(order_id)
    if not order:
        flash("Commande introuvable.", "danger")
        return redirect(url_for("suppliers.index"))
    if request.method == "POST":
        amount = request.form.get("amount", 0)
        payment_method = request.form.get("payment_method", "especes")
        notes = request.form.get("notes", "").strip()
        success, msg = pay_order(order_id, session["user_id"], amount, payment_method, notes)
        flash(msg, "success" if success else "danger")
        if success:
            return redirect(url_for("payments.index"))
    return render_template("suppliers/pay.html", order=order)


@payment_bp.route("/my-activity")
@roles_required("stock_manager", "admin")
def my_activity():
    user_id = session["user_id"]
    orders, payments = get_manager_activity(user_id)
    return render_template("suppliers/my_activity.html",
                           orders=orders, payments=payments)
