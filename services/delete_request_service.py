from models.delete_request import DeleteRequest


def request_deletion(product_id, requested_by, reason):
    if not reason.strip():
        return False, "Veuillez indiquer une raison."
    success = DeleteRequest.create(product_id, requested_by, reason)
    if not success:
        return False, "Une demande est déjà en attente pour ce produit."
    return True, "Demande de suppression envoyée à l'administrateur."


def get_all_requests():
    return DeleteRequest.get_all()


def get_pending_requests():
    return DeleteRequest.get_pending()


def approve_request(request_id, resolved_by):
    DeleteRequest.approve(request_id, resolved_by)
    return True, "Produit supprimé avec succès."


def reject_request(request_id, resolved_by):
    DeleteRequest.reject(request_id, resolved_by)
    return True, "Demande rejetée."


def count_pending():
    return DeleteRequest.count_pending()
