from flask import Blueprint, render_template, request, redirect, url_for, flash
from controllers.decorators import roles_required
from services.stock_service import get_all_stock, update_stock, get_low_stock

stock_bp = Blueprint("stock", __name__, url_prefix="/stock")


@stock_bp.route("/")
@roles_required("admin", "stock_manager")
def index():
    stocks = get_all_stock()
    low_stock = get_low_stock()
    return render_template("stock/index.html", stocks=stocks, low_stock=low_stock)


@stock_bp.route("/update/<int:product_id>", methods=["POST"])
@roles_required("admin", "stock_manager")
def update(product_id):
    quantity = request.form.get("quantity", 0)
    min_quantity = request.form.get("min_quantity", 5)
    update_stock(product_id, quantity, min_quantity)
    flash("Stock mis à jour.", "success")
    return redirect(url_for("stock.index"))
