import os
from flask import Flask, redirect, url_for
from config import SECRET_KEY, UPLOAD_FOLDER, MAX_CONTENT_LENGTH
from database.db import init_db

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize database + create default admin
with app.app_context():
    init_db()
    from models.user import User
    if not User.find_by_username("admin"):
        User.create("admin", "admin@gestionpro.com", "admin123", "admin")
        print(">>> Compte admin créé : admin / admin123")

# Register blueprints
from controllers.auth_controller import auth_bp
from controllers.product_controller import product_bp
from controllers.stock_controller import stock_bp
from controllers.sale_controller import sale_bp
from controllers.dashboard_controller import dashboard_bp
from controllers.supplier_order_controller import supplier_bp
from controllers.delete_request_controller import delete_request_bp
from controllers.seller_activity_controller import seller_activity_bp
from controllers.supplier_payment_controller import payment_bp
from controllers.user_controller import user_bp

app.register_blueprint(auth_bp)
app.register_blueprint(product_bp)
app.register_blueprint(stock_bp)
app.register_blueprint(sale_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(supplier_bp)
app.register_blueprint(delete_request_bp)
app.register_blueprint(seller_activity_bp)
app.register_blueprint(payment_bp)
app.register_blueprint(user_bp)


@app.route("/")
def index():
    return redirect(url_for("dashboard.index"))


if __name__ == "__main__":
    app.run(debug=True)
