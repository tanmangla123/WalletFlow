
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from decimal import Decimal, InvalidOperation
import secrets

from extensions import db
from models import User, Wallet, Transaction, Ledger

wallet_bp = Blueprint("wallet", __name__)


def get_amount(value):
    try:
        amount = Decimal(value).quantize(Decimal("0.01"))

        if (
            not amount.is_finite()
            or amount <= 0
            or amount > Decimal("100000.00")
        ):
            return None

        return amount

    except (InvalidOperation, TypeError, ValueError):
        return None


def matching_transaction(key, sender_id, receiver_id, amount):
    """Check whether a key belongs to the exact same transfer."""
    existing = Transaction.query.filter_by(
        idempotency_key=key
    ).first()

    if not existing:
        return None

    same_request = (
        existing.transaction_type == "TRANSFER"
        and existing.sender_wallet_id == sender_id
        and existing.receiver_wallet_id == receiver_id
        and Decimal(existing.amount) == amount
    )

    return existing if same_request else False


@wallet_bp.route("/add-money", methods=["GET", "POST"])
def add_money():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        amount = get_amount(request.form.get("amount", ""))

        if amount is None:
            flash("Enter a valid amount.", "error")
            return redirect(url_for("wallet.add_money"))

        try:
            wallet = db.session.execute(
                select(Wallet)
                .where(Wallet.user_id == session["user_id"])
                .with_for_update()
            ).scalar_one()

            wallet.balance = Decimal(wallet.balance) + amount

            transaction = Transaction(
                receiver_wallet_id=wallet.id,
                transaction_type="DEPOSIT",
                amount=amount,
                description="Simulated wallet deposit"
            )

            db.session.add(transaction)
            db.session.flush()

            db.session.add(Ledger(
                transaction_id=transaction.id,
                wallet_id=wallet.id,
                entry_type="CREDIT",
                amount=amount
            ))

            db.session.commit()
            flash("Simulated money added successfully!", "success")

        except Exception:
            db.session.rollback()
            flash("Transaction failed. Please try again.", "error")

        return redirect(url_for("dashboard.dashboard"))

    wallet = Wallet.query.filter_by(
        user_id=session["user_id"]
    ).first_or_404()

    return render_template("add_money.html", wallet=wallet)


@wallet_bp.route("/transfer", methods=["GET", "POST"])
def transfer():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        amount = get_amount(request.form.get("amount", ""))
        idempotency_key = request.form.get(
            "idempotency_key", ""
        ).strip()

        if (
            not email
            or amount is None
            or not idempotency_key
            or len(idempotency_key) > 64
        ):
            flash("Invalid transfer details. Please try again.", "error")
            return redirect(url_for("wallet.transfer"))

        sender_user = db.session.get(User, session["user_id"])
        receiver_user = User.query.filter_by(email=email).first()

        if not sender_user or not receiver_user:
            flash("Recipient not found.", "error")
            return redirect(url_for("wallet.transfer"))

        if sender_user.id == receiver_user.id:
            flash("You cannot transfer to yourself.", "error")
            return redirect(url_for("wallet.transfer"))

        sender_wallet_id = sender_user.wallet.id
        receiver_wallet_id = receiver_user.wallet.id

        try:
            # Lock both wallets in a consistent order.
            wallet_ids = sorted([
                sender_wallet_id,
                receiver_wallet_id
            ])

            locked_wallets = db.session.execute(
                select(Wallet)
                .where(Wallet.id.in_(wallet_ids))
                .order_by(Wallet.id)
                .with_for_update()
            ).scalars().all()

            wallets = {w.id: w for w in locked_wallets}

            sender = wallets[sender_wallet_id]
            receiver = wallets[receiver_wallet_id]

            # Check whether this request was already processed.
            existing = matching_transaction(
                idempotency_key,
                sender.id,
                receiver.id,
                amount
            )

            if existing is False:
                db.session.rollback()
                flash(
                    "This request key was already used for a different transfer.",
                    "error"
                )
                return redirect(url_for("dashboard.dashboard"))

            if existing:
                db.session.rollback()
                flash(
                    "This transfer was already processed. No duplicate was created.",
                    "success"
                )
                return redirect(url_for("dashboard.dashboard"))

            if Decimal(sender.balance) < amount:
                db.session.rollback()
                flash("Insufficient wallet balance.", "error")
                return redirect(url_for("wallet.transfer"))

            # Update both balances.
            sender.balance = Decimal(sender.balance) - amount
            receiver.balance = Decimal(receiver.balance) + amount

            transaction = Transaction(
                sender_wallet_id=sender.id,
                receiver_wallet_id=receiver.id,
                transaction_type="TRANSFER",
                amount=amount,
                idempotency_key=idempotency_key,
                description=f"Transfer to {receiver_user.email}"
            )

            db.session.add(transaction)
            db.session.flush()

            # Create matching ledger entries.
            db.session.add_all([
                Ledger(
                    transaction_id=transaction.id,
                    wallet_id=sender.id,
                    entry_type="DEBIT",
                    amount=amount
                ),
                Ledger(
                    transaction_id=transaction.id,
                    wallet_id=receiver.id,
                    entry_type="CREDIT",
                    amount=amount
                )
            ])

            db.session.commit()

            flash("Simulated transfer completed!", "success")

        except IntegrityError:
            db.session.rollback()

            # Another concurrent request may have inserted this key.
            existing = matching_transaction(
                idempotency_key,
                sender_wallet_id,
                receiver_wallet_id,
                amount
            )

            if existing:
                flash(
                    "This transfer was already processed. No duplicate was created.",
                    "success"
                )
            else:
                flash(
                    "Transfer could not be completed. Please try again.",
                    "error"
                )

        except Exception:
            db.session.rollback()
            flash(
                "Transfer failed. No balance changes were saved.",
                "error"
            )

        return redirect(url_for("dashboard.dashboard"))

    wallet = Wallet.query.filter_by(
        user_id=session["user_id"]
    ).first_or_404()

    idempotency_key = secrets.token_urlsafe(32)

    return render_template(
        "transfer.html",
        wallet=wallet,
        idempotency_key=idempotency_key
    )
