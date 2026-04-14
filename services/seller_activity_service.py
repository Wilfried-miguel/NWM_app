from models.user_session import UserSession
from models.user import User


def get_all_sellers():
    return User.get_all_by_role("seller")


def get_sellers_summary():
    return UserSession.get_sellers_summary()


def get_all_sessions():
    return UserSession.get_all_seller_sessions()


def get_sessions_for_seller(user_id):
    return UserSession.get_sessions_for_seller(user_id)


def get_sales_during_session(user_id, login_at, logout_at):
    return UserSession.get_sales_during_session(user_id, login_at, logout_at)
