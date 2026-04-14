from models.stock import Stock


def get_all_stock():
    return Stock.get_all_with_products()


def update_stock(product_id, quantity, min_quantity):
    Stock.update(product_id, int(quantity), int(min_quantity))


def get_low_stock():
    return Stock.get_low_stock()


def get_stock_for_product(product_id):
    return Stock.find_by_product(product_id)
