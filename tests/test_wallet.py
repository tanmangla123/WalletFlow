
from decimal import Decimal

import pytest

from models import User, Wallet, Transaction, Ledger


def register(client, name, email):
    return client.post("/register", data={
        "name": name,
        "email": email,
        "password": "password123"
    })


def login(client, email):
    return client.post("/login", data={
        "email": email,
        "password": "password123"
    })


def get_wallet(email):
    user = User.query.filter_by(email=email).first()
    return Wallet.query.filter_by(user_id=user.id).first()


def test_deposit_success(client):
    register(client, "Tanya", "tanya@test.com")
    login(client, "tanya@test.com")

    response = client.post("/add-money", data={
        "amount": "1000"
    })

    assert response.status_code == 302

    wallet = get_wallet("tanya@test.com")

    assert wallet.balance == Decimal("1000.00")

    transaction = Transaction.query.filter_by(
        transaction_type="DEPOSIT"
    ).first()

    assert transaction is not None
    assert transaction.amount == Decimal("1000.00")

    ledger = Ledger.query.filter_by(
        transaction_id=transaction.id
    ).all()

    assert len(ledger) == 1
    assert ledger[0].entry_type == "CREDIT"
    assert ledger[0].amount == Decimal("1000.00")


@pytest.mark.parametrize("amount", [
    "0", "-100", "abc", "100000.01", "NaN"
])
def test_invalid_deposit_rejected(client, amount):
    register(client, "Tanya", "tanya@test.com")
    login(client, "tanya@test.com")

    client.post("/add-money", data={"amount": amount})

    wallet = get_wallet("tanya@test.com")

    assert wallet.balance == Decimal("0.00")
    assert Transaction.query.count() == 0
    assert Ledger.query.count() == 0


def test_successful_transfer(client):
    register(client, "Tanya", "tanya@test.com")
    register(client, "Receiver", "receiver@test.com")

    login(client, "tanya@test.com")

    client.post("/add-money", data={"amount": "1000"})

    response = client.post("/transfer", data={
        "email": "receiver@test.com",
        "amount": "200",
        "idempotency_key": "test-transfer-001"
    })

    assert response.status_code == 302

    sender = get_wallet("tanya@test.com")
    receiver = get_wallet("receiver@test.com")

    assert sender.balance == Decimal("800.00")
    assert receiver.balance == Decimal("200.00")

    transaction = Transaction.query.filter_by(
        idempotency_key="test-transfer-001"
    ).first()

    assert transaction is not None
    assert transaction.transaction_type == "TRANSFER"

    entries = Ledger.query.filter_by(
        transaction_id=transaction.id
    ).all()

    assert len(entries) == 2

    debit = next(e for e in entries if e.entry_type == "DEBIT")
    credit = next(e for e in entries if e.entry_type == "CREDIT")

    assert debit.amount == Decimal("200.00")
    assert credit.amount == Decimal("200.00")


def test_insufficient_balance_rejected(client):
    register(client, "Tanya", "tanya@test.com")
    register(client, "Receiver", "receiver@test.com")

    login(client, "tanya@test.com")

    response = client.post("/transfer", data={
        "email": "receiver@test.com",
        "amount": "500",
        "idempotency_key": "insufficient-001"
    })

    assert response.status_code == 302

    assert get_wallet("tanya@test.com").balance == Decimal("0.00")
    assert get_wallet("receiver@test.com").balance == Decimal("0.00")

    assert Transaction.query.count() == 0
    assert Ledger.query.count() == 0


def test_self_transfer_rejected(client):
    register(client, "Tanya", "tanya@test.com")
    login(client, "tanya@test.com")

    client.post("/add-money", data={"amount": "500"})

    response = client.post("/transfer", data={
        "email": "tanya@test.com",
        "amount": "100",
        "idempotency_key": "self-transfer-001"
    })

    assert response.status_code == 302

    assert get_wallet("tanya@test.com").balance == Decimal("500.00")
    assert Transaction.query.filter_by(
        transaction_type="TRANSFER"
    ).count() == 0


def test_duplicate_transfer_not_processed_twice(client):
    register(client, "Tanya", "tanya@test.com")
    register(client, "Receiver", "receiver@test.com")

    login(client, "tanya@test.com")

    client.post("/add-money", data={"amount": "1000"})

    transfer_data = {
        "email": "receiver@test.com",
        "amount": "200",
        "idempotency_key": "duplicate-test-001"
    }

    client.post("/transfer", data=transfer_data)
    client.post("/transfer", data=transfer_data)

    assert get_wallet("tanya@test.com").balance == Decimal("800.00")
    assert get_wallet("receiver@test.com").balance == Decimal("200.00")

    assert Transaction.query.filter_by(
        idempotency_key="duplicate-test-001"
    ).count() == 1

    transaction = Transaction.query.filter_by(
        idempotency_key="duplicate-test-001"
    ).first()

    assert Ledger.query.filter_by(
        transaction_id=transaction.id
    ).count() == 2


def test_same_key_with_different_amount_rejected(client):
    register(client, "Tanya", "tanya@test.com")
    register(client, "Receiver", "receiver@test.com")

    login(client, "tanya@test.com")

    client.post("/add-money", data={"amount": "1000"})

    client.post("/transfer", data={
        "email": "receiver@test.com",
        "amount": "200",
        "idempotency_key": "reused-key-001"
    })

    client.post("/transfer", data={
        "email": "receiver@test.com",
        "amount": "300",
        "idempotency_key": "reused-key-001"
    })

    assert get_wallet("tanya@test.com").balance == Decimal("800.00")
    assert get_wallet("receiver@test.com").balance == Decimal("200.00")

    assert Transaction.query.filter_by(
        idempotency_key="reused-key-001"
    ).count() == 1
