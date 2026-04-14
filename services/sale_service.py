from models.sale import Sale
from models.stock import Stock


def record_sale(product_id, user_id, quantity, unit_price):
    stock = Stock.find_by_product(product_id)
    if not stock or stock.quantity < int(quantity):
        return False, "Stock insuffisant."
    Sale.create(product_id, user_id, int(quantity), float(unit_price))
    return True, "Vente enregistrée avec succès."


def get_sales_history():
    return Sale.get_all()


def get_sales_stats():
    return Sale.get_stats()


def get_monthly_sales():
    rows = Sale.get_monthly()
    return [dict(r) for r in rows]


def get_top_products():
    rows = Sale.get_top_products()
    return [dict(r) for r in rows]
