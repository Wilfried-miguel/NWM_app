from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from controllers.decorators import roles_required
from services.sale_service import record_sale, get_sales_history
from services.product_service import get_products
from services.stock_service import get_all_stock

sale_bp = Blueprint("sales", __name__, url_prefix="/sales")


@sale_bp.route("/")
@roles_required("admin", "seller")
def history():
    sales = get_sales_history()
    return render_template("sales/history.html", sales=sales)


@sale_bp.route("/add", methods=["GET", "POST"])
@roles_required("admin", "seller")
def add():
    # Récupérer les produits avec leur stock disponible
    stock_rows = get_all_stock()
    # Construire un dict product_id -> quantité
    stock_map = {row["product_id"]: row["quantity"] for row in stock_rows}
    products = get_products()

    if request.method == "POST":
        product_id = request.form.get("product_id")
        quantity = request.form.get("quantity", 1)
        unit_price = request.form.get("unit_price", 0)
        user_id = session.get("user_id")
        success, msg = record_sale(product_id, user_id, quantity, unit_price)
        flash(msg, "success" if success else "danger")
        if success:
            return redirect(url_for("sales.history"))

    return render_template("sales/add.html", products=products, stock_map=stock_map)
