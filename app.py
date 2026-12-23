
from flask import Flask, redirect, url_for
from flask_wtf.csrf import CSRFProtect
from datetime import timezone, timedelta

from config import Config
from extensions import db, migrate

csrf = CSRFProtect()

IST = timezone(timedelta(hours=5, minutes=30))


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = False

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    from models import User, Wallet, Transaction, Ledger

    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.wallet import wallet_bp
    from routes.transactions import transactions_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(wallet_bp)
    app.register_blueprint(transactions_bp)

    @app.template_filter("ist")
    def format_ist(value):
        if value is None:
            return ""

        # Database timestamps are assumed to be UTC.
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        return value.astimezone(IST).strftime(
            "%d %b %Y, %I:%M %p"
        )

    @app.route("/")
    def home():
        return redirect(url_for("auth.login"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
