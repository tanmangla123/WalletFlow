
from models import User, Wallet, Transaction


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


def test_transaction_history_requires_login(client):
    response = client.get("/transactions")

    assert response.status_code == 302
    assert "/login" in response.location


def test_user_cannot_view_another_users_transaction(client):
    register(client, "Tanya", "tanya@test.com")
    register(client, "Receiver", "receiver@test.com")
    register(client, "Third", "third@test.com")

    login(client, "tanya@test.com")

    client.post("/add-money", data={"amount": "500"})

    client.post("/transfer", data={
        "email": "receiver@test.com",
        "amount": "100",
        "idempotency_key": "access-test-001"
    })

    transaction = Transaction.query.filter_by(
        idempotency_key="access-test-001"
    ).first()

    client.post("/logout")

    login(client, "third@test.com")

    response = client.get(
        f"/transactions/{transaction.reference}"
    )

    assert response.status_code == 404
