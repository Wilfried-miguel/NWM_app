from flask import Blueprint, render_template, redirect, url_for, session
from controllers.decorators import login_required
from services.sale_service import get_sales_stats, get_monthly_sales, get_top_products
from services.stock_service import get_low_stock
from services.product_service import get_products
from services.supplier_order_service import count_pending as count_pending_orders
from services.delete_request_service import count_pending as count_pending_deletions

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def index():
    role = session.get("role")

    if role == "seller":
        return render_template("dashboard/seller.html")

    stats = get_sales_stats()
    monthly = get_monthly_sales()
    top_products = get_top_products()
    low_stock = get_low_stock()
    total_products = len(get_products())
    pending_orders = count_pending_orders()
    pending_deletions = count_pending_deletions() if role == "admin" else 0

    return render_template("dashboard/index.html",
                           stats=stats,
                           monthly=monthly,
                           top_products=top_products,
                           low_stock=low_stock,
                           total_products=total_products,
                           pending_orders=pending_orders,
                           pending_deletions=pending_deletions,
                           role=role)
