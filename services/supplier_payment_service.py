from models.supplier_payment import SupplierPayment
from models.supplier_order import SupplierOrder


def pay_order(order_id, paid_by, amount, payment_method, notes=None):
    order = SupplierOrder.find_by_id(order_id)
    if not order:
        return False, "Commande introuvable."
    if order["status"] not in ("recu", "en_attente"):
        return False, "Cette commande a déjà été payée ou annulée."
    if float(amount) <= 0:
        return False, "Le montant doit être supérieur à 0."
    SupplierPayment.create(order_id, paid_by, amount, payment_method, notes)
    return True, "Paiement enregistré avec succès."


def get_all_payments():
    rows = SupplierPayment.get_all()
    return [dict(r) for r in rows]


def get_manager_activity(user_id):
    orders, payments = SupplierPayment.get_manager_activity(user_id)
    return [dict(r) for r in orders], [dict(r) for r in payments]


def get_payment_stats():
    return SupplierPayment.get_stats()
