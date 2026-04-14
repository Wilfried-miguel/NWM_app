from models.supplier_order import SupplierOrder


def create_order(product_id, requested_by, supplier_name, quantity, notes=None):
    if int(quantity) <= 0:
        return False, "La quantité doit être supérieure à 0."
    SupplierOrder.create(product_id, requested_by, supplier_name, int(quantity), notes)
    return True, "Commande fournisseur créée avec succès."


def get_all_orders():
    return SupplierOrder.get_all()


def receive_order(order_id):
    SupplierOrder.mark_received(order_id)
    return True, "Commande reçue. Stock mis à jour."


def cancel_order(order_id):
    SupplierOrder.cancel(order_id)
    return True, "Commande annulée."


def count_pending():
    return SupplierOrder.count_pending()
