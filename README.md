# WalletFlow

A full-stack simulated digital wallet application built using Flask and MySQL. It demonstrates user authentication, wallet balance management, simulated transfers, and transaction tracking.

## Tech Stack
- **Backend:** Python, Flask
- **Database:** MySQL
- **ORM:** SQLAlchemy
- **Frontend:** HTML, CSS, JavaScript
- **Testing:** Pytest
- **Version Control:** Git, GitHub

## Features
- User registration and login
- Wallet creation and balance management
- Simulated money deposits
- Wallet-to-wallet transfers
- Transaction history and details
- Debit and credit ledger entries
- Duplicate transaction prevention
- Form validation and CSRF protection

## Screenshots

### Login & Registration
![Login](screenshots/login.png)

### Wallet Dashboard
![Dashboard](screenshots/dashboard.png)

### Money Transfer
![Transfer](screenshots/transfer.png)

### Transaction History
![Transactions](screenshots/transactions.png)

### Transaction Details
![Transaction Details](screenshots/transaction-details.png)

### Transfer Confirmation
![Transfer Success](screenshots/transfer-success.png)

## Run Locally

```bash
git clone https://github.com/tanmangla123/WalletFlow.git
cd WalletFlow

python -m venv venv
```

Activate the virtual environment and install dependencies:

```bash
pip install -r requirements.txt
```

Configure your MySQL database and environment variables, then run:

```bash
python app.py
```

## Run Tests

```bash
python -m pytest -v
```

**Note:** WalletFlow is an educational simulation. It does not process real payments or connect to banking services.