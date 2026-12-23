
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, abort
)
from sqlalchemy import or_

from models import Transaction, Wallet

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.route("/transactions")
def history():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    wallet = Wallet.query.filter_by(
        user_id=session["user_id"]
    ).first_or_404()

    query = Transaction.query.filter(
        or_(
            Transaction.sender_wallet_id == wallet.id,
            Transaction.receiver_wallet_id == wallet.id
        )
    )

    transaction_type = request.args.get("type", "").upper()
    search = request.args.get("search", "").strip()

    if transaction_type in ["DEPOSIT", "TRANSFER"]:
        query = query.filter(
            Transaction.transaction_type == transaction_type
        )

    if search:
        query = query.filter(
            Transaction.reference.contains(search)
        )

    transactions = query.order_by(
        Transaction.created_at.desc()
    ).all()

    return render_template(
        "transactions.html",
        transactions=transactions,
        wallet=wallet
    )


@transactions_bp.route("/transactions/<string:reference>")
def detail(reference):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    wallet = Wallet.query.filter_by(
        user_id=session["user_id"]
    ).first_or_404()

    transaction = Transaction.query.filter(
        Transaction.reference == reference,
        or_(
            Transaction.sender_wallet_id == wallet.id,
            Transaction.receiver_wallet_id == wallet.id
        )
    ).first_or_404()

    return render_template(
        "transaction_detail.html",
        transaction=transaction,
        wallet=wallet
    )
