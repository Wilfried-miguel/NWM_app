import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

SECRET_KEY = "sigma_hei2_secret_key_2024"

DATABASE_PATH = os.path.join(BASE_DIR, "database", "gestion_produits.db")

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads", "products")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
