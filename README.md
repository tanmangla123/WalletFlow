# WalletFlow – Simulated Digital Wallet

WalletFlow is a full-stack digital wallet simulation built using Python, Flask, MySQL and SQLAlchemy. It demonstrates backend development concepts such as authentication, transaction processing, database consistency and secure request handling.

**Note:** WalletFlow is an educational simulation. It does not connect to real banks or process real payments.

## Features

- User registration and login with hashed passwords.
- Individual wallet creation for registered users.
- Simulated wallet deposits.
- Transfers between registered users.
- Balance validation and insufficient-funds protection.
- Prevention of self-transfers.
- Idempotency keys to prevent duplicate transfer processing.
- Transaction history and individual transaction details.
- Double-entry-style debit and credit ledger records for transfers.
- CSRF protection and session security.
- IST timestamp formatting.
- Automated tests using pytest.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Jinja2, Tailwind CSS |
| Database | MySQL |
| ORM | Flask-SQLAlchemy, SQLAlchemy |
| Database migrations | Flask-Migrate |
| Authentication | Werkzeug password hashing |
| Security | Flask-WTF, CSRF protection |
| Testing | Pytest |

## Project Structure

```text
WalletFlow/
├── app.py
├── config.py
├── extensions.py
├── admin.py
├── models/
│   ├── user.py
│   ├── wallet.py
│   ├── transaction.py
│   └── ledger.py
├── routes/
│   ├── auth.py
│   ├── dashboard.py
│   ├── wallet.py
│   └── transactions.py
├── templates/
├── migrations/
├── tests/
└── requirements.txt
```

## Local Setup

1. Clone the repository.

```bash
git clone YOUR_REPOSITORY_URL
cd WalletFlow
```

2. Create and activate a virtual environment.

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

3. Install dependencies.

```bash
python -m pip install -r requirements.txt
```

4. Create a MySQL database named `walletflow_db`.

5. Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
DB_USER=your-mysql-username
DB_PASSWORD=your-mysql-password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=walletflow_db
```

Use your own local credentials. Never commit `.env` to GitHub.

6. Apply database migrations.

```bash
flask --app app db upgrade
```

7. Start the application.

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Running Tests

```bash
python -m pytest -v
```

The project currently has **19 passing automated tests**, covering authentication, wallet creation, deposits, transfers, validation, duplicate prevention, ledger entries and transaction access restrictions.

The automated tests use an isolated in-memory SQLite database and do not modify the application's MySQL database.

## Important Notes

- All wallet balances and deposits are simulated.
- No real financial transactions or bank integrations are supported.
- SQLite tests do not establish MySQL concurrent transaction safety.
- The application requires production configuration and deployment testing before public use.

## Author

Tanya

B.Tech – Computer Science and Engineering (AI & Data Science)
