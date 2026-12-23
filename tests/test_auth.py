
from models import User, Wallet


def register(client, name="Tanya", email="tanya@test.com",
             password="password123"):
    return client.post("/register", data={
        "name": name,
        "email": email,
        "password": password
    })


def test_registration_creates_user_and_wallet(client):
    response = register(client)

    assert response.status_code == 302

    user = User.query.filter_by(email="tanya@test.com").first()

    assert user is not None
    assert user.name == "Tanya"
    assert user.wallet is not None
    assert user.wallet.balance == 0


def test_password_is_hashed(client):
    register(client)

    user = User.query.filter_by(email="tanya@test.com").first()

    assert user.password != "password123"
    assert user.check_password("password123")
    assert not user.check_password("wrongpassword")


def test_duplicate_email_registration(client):
    register(client)
    response = register(client)

    assert response.status_code == 302
    assert User.query.filter_by(email="tanya@test.com").count() == 1


def test_login_success(client):
    register(client)

    response = client.post("/login", data={
        "email": "TANYA@TEST.COM",
        "password": "password123"
    })

    assert response.status_code == 302
    assert response.location.endswith("/dashboard")


def test_login_rejects_wrong_password(client):
    register(client)

    response = client.post("/login", data={
        "email": "tanya@test.com",
        "password": "wrongpassword"
    })

    assert response.status_code == 200

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_wallet_requires_login(client):
    response = client.get("/add-money")

    assert response.status_code == 302
    assert "/login" in response.location
