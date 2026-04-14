from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from controllers.decorators import login_required, roles_required
from services.supplier_order_service import (
    create_order, get_all_orders, receive_order, cancel_order
)
from services.product_service import get_products

supplier_bp = Blueprint("suppliers", __name__, url_prefix="/suppliers")


@supplier_bp.route("/")
@roles_required("admin", "stock_manager")
def index():
    orders = get_all_orders()
    return render_template("suppliers/index.html", orders=orders)


@supplier_bp.route("/add", methods=["GET", "POST"])
@roles_required("admin", "stock_manager")
def add():
    products = get_products()
    if request.method == "POST":
        product_id = request.form.get("product_id")
        supplier_name = request.form.get("supplier_name", "").strip()
        quantity = request.form.get("quantity", 0)
        notes = request.form.get("notes", "").strip()
        if not product_id or not supplier_name:
            flash("Produit et fournisseur sont obligatoires.", "danger")
        else:
            success, msg = create_order(product_id, session["user_id"], supplier_name, quantity, notes)
            flash(msg, "success" if success else "danger")
            if success:
                return redirect(url_for("suppliers.index"))
    return render_template("suppliers/add.html", products=products)


@supplier_bp.route("/receive/<int:order_id>", methods=["POST"])
@roles_required("admin", "stock_manager")
def receive(order_id):
    success, msg = receive_order(order_id)
    flash(msg, "success" if success else "danger")
    return redirect(url_for("suppliers.index"))


@supplier_bp.route("/cancel/<int:order_id>", methods=["POST"])
@roles_required("admin", "stock_manager")
def cancel(order_id):
    success, msg = cancel_order(order_id)
    flash(msg, "success" if success else "danger")
    return redirect(url_for("suppliers.index"))
