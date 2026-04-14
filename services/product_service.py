import os
from werkzeug.utils import secure_filename
from models.product import Product
from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Make filename unique
        base, ext = os.path.splitext(filename)
        import time
        filename = f"{base}_{int(time.time())}{ext}"
        path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(path)
        return f"uploads/products/{filename}"
    return None


def add_product(name, description, price, category, image_file=None):
    image_path = None
    if image_file:
        image_path = save_image(image_file)
    product_id = Product.create(name, description, float(price), category, image_path)
    return product_id


def edit_product(product_id, name, description, price, category, image_file=None):
    image_path = None
    if image_file and image_file.filename:
        image_path = save_image(image_file)
    Product.update(product_id, name, description, float(price), category, image_path)


def delete_product(product_id):
    product = Product.find_by_id(product_id)
    if product and product.image_path:
        full_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", product.image_path)
        if os.path.exists(full_path):
            os.remove(full_path)
    Product.delete(product_id)


def get_products(search=None, category=None):
    return Product.get_all(search, category)


def get_product(product_id):
    return Product.find_by_id(product_id)


def get_categories():
    return Product.get_categories()
