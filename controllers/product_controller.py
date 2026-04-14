from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from controllers.decorators import login_required, admin_required, roles_required
from services.product_service import (
    add_product, edit_product, delete_product,
    get_products, get_product, get_categories
)
from services.delete_request_service import request_deletion

product_bp = Blueprint("products", __name__, url_prefix="/products")


@product_bp.route("/")
@login_required
def index():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "")
    products = get_products(search or None, category or None)
    categories = get_categories()
    return render_template("products/index.html", products=products,
                           categories=categories, search=search, selected_category=category)


@product_bp.route("/add", methods=["GET", "POST"])
@roles_required("admin", "stock_manager")
def add():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", 0)
        category = request.form.get("category", "").strip()
        image_file = request.files.get("image")
        if not name or not price:
            flash("Le nom et le prix sont obligatoires.", "danger")
        else:
            add_product(name, description, price, category, image_file)
            flash("Produit ajouté avec succès.", "success")
            return redirect(url_for("products.index"))
    return render_template("products/add.html")


@product_bp.route("/edit/<int:product_id>", methods=["GET", "POST"])
@roles_required("admin", "stock_manager")
def edit(product_id):
    product = get_product(product_id)
    if not product:
        flash("Produit introuvable.", "danger")
        return redirect(url_for("products.index"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", 0)
        category = request.form.get("category", "").strip()
        image_file = request.files.get("image")
        edit_product(product_id, name, description, price, category, image_file)
        flash("Produit modifié avec succès.", "success")
        return redirect(url_for("products.index"))
    return render_template("products/edit.html", product=product)


@product_bp.route("/delete/<int:product_id>", methods=["POST"])
@admin_required
def delete(product_id):
    delete_product(product_id)
    flash("Produit supprimé.", "success")
    return redirect(url_for("products.index"))


@product_bp.route("/request-delete/<int:product_id>", methods=["POST"])
@roles_required("stock_manager")
def request_delete(product_id):
    reason = request.form.get("reason", "").strip()
    success, msg = request_deletion(product_id, session["user_id"], reason)
    flash(msg, "success" if success else "danger")
    return redirect(url_for("products.index"))


@product_bp.route("/<int:product_id>")
@login_required
def detail(product_id):
    from services.stock_service import get_stock_for_product
    product = get_product(product_id)
    if not product:
        flash("Produit introuvable.", "danger")
        return redirect(url_for("products.index"))
    stock = get_stock_for_product(product_id)
    return render_template("products/detail.html", product=product, stock=stock)
