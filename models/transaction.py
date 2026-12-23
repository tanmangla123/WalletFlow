
from extensions import db
from datetime import datetime
import uuid


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)

    reference = db.Column(
        db.String(36),
        unique=True,
        nullable=False,
        default=lambda: str(uuid.uuid4())
    )

    # Prevents duplicate processing of the same request
    idempotency_key = db.Column(
        db.String(64),
        unique=True,
        nullable=True
    )

    sender_wallet_id = db.Column(
        db.Integer,
        db.ForeignKey("wallets.id"),
        nullable=True
    )

    receiver_wallet_id = db.Column(
        db.Integer,
        db.ForeignKey("wallets.id"),
        nullable=True
    )

    transaction_type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(20), default="SUCCESS")
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sender = db.relationship(
        "Wallet",
        foreign_keys=[sender_wallet_id]
    )

    receiver = db.relationship(
        "Wallet",
        foreign_keys=[receiver_wallet_id]
    )
