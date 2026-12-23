
from flask import Blueprint, render_template, redirect, url_for, session
from sqlalchemy import func
from extensions import db
from models import User, Wallet, Transaction

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get_or_404(session["user_id"])

    wallet = Wallet.query.filter_by(
        user_id=user.id
    ).first_or_404()

    total_deposits = db.session.query(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.receiver_wallet_id == wallet.id,
        Transaction.transaction_type == "DEPOSIT"
    ).scalar()

    total_sent = db.session.query(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.sender_wallet_id == wallet.id,
        Transaction.transaction_type == "TRANSFER"
    ).scalar()

    total_received = db.session.query(
        func.coalesce(func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.receiver_wallet_id == wallet.id,
        Transaction.transaction_type == "TRANSFER"
    ).scalar()

    recent_transactions = Transaction.query.filter(
        (Transaction.sender_wallet_id == wallet.id) |
        (Transaction.receiver_wallet_id == wallet.id)
    ).order_by(
        Transaction.created_at.desc()
    ).limit(5).all()

    return render_template(
        "dashboard.html",
        user=user,
        wallet=wallet,
        total_deposits=total_deposits,
        total_sent=total_sent,
        total_received=total_received,
        recent_transactions=recent_transactions
    )
