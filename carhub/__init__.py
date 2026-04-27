from pathlib import Path

from flask import Flask, current_app

from .config import Config
from .extensions import db
from .models import Car, Customer, CustomerKind, Role, User
from .security import load_current_user
from .utils import money


def create_app(config_class=Config):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(config_class)

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY is required. Set it in Render or in a local .env file.")
    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("DATABASE_URL is required. Configure your Supabase PostgreSQL connection string.")

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["PDF_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)

    app.before_request(load_current_user)
    app.jinja_env.filters["money"] = money

    from .blueprints.api import api_bp
    from .blueprints.auth import auth_bp
    from .blueprints.customers import customers_bp
    from .blueprints.dashboard import dashboard_bp
    from .blueprints.errors import errors_bp
    from .blueprints.exports import exports_bp
    from .blueprints.inventory import inventory_bp
    from .blueprints.transactions import transactions_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(exports_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(errors_bp)

    register_cli(app)

    if app.config["AUTO_CREATE_TABLES"]:
        with app.app_context():
            db.create_all()
            seed_defaults()

    return app


def seed_defaults() -> None:
    admin_email = current_app.config["DEFAULT_ADMIN_EMAIL"]
    admin_password = current_app.config["DEFAULT_ADMIN_PASSWORD"]
    dealer_email = current_app.config["DEFAULT_DEALER_EMAIL"]
    dealer_password = current_app.config["DEFAULT_DEALER_PASSWORD"]

    if admin_password and not User.query.filter_by(email=admin_email).first():
        admin = User(name="Marketplace Admin", email=admin_email, role=Role.ADMIN.value, phone="9000000000")
        admin.set_password(admin_password)
        db.session.add(admin)
    elif not admin_password:
        current_app.logger.warning("DEFAULT_ADMIN_PASSWORD is not set; default admin account was not created.")

    if dealer_password and not User.query.filter_by(email=dealer_email).first():
        dealer = User(name="Prime Motors Dealer", email=dealer_email, role=Role.DEALER.value, phone="9111111111")
        dealer.set_password(dealer_password)
        db.session.add(dealer)
    elif not dealer_password:
        current_app.logger.warning("DEFAULT_DEALER_PASSWORD is not set; default dealer account was not created.")

    if not Customer.query.filter_by(email="buyer@example.com").first():
        db.session.add(
            Customer(
                name="Aarav Mehta",
                email="buyer@example.com",
                phone="9876500001",
                kind=CustomerKind.BUYER.value,
                city="Pune",
                address="Koregaon Park, Pune",
                notes="Interested in compact automatic cars.",
            )
        )

    seller = Customer.query.filter_by(email="seller@example.com").first()
    if not seller:
        seller = Customer(
                name="Neha Kapoor",
                email="seller@example.com",
                phone="9876500002",
                kind=CustomerKind.SELLER.value,
                city="Mumbai",
                address="Andheri West, Mumbai",
                notes="Prefers quick settlement.",
            )
        db.session.add(seller)

    db.session.flush()
    dealer = User.query.filter_by(email=dealer_email).first()
    if not Car.query.first() and dealer and seller:
        db.session.add_all(
            [
                Car(
                    title="2021 Hyundai Creta SX",
                    brand="Hyundai",
                    model="Creta",
                    variant="SX",
                    year=2021,
                    price=1425000,
                    km_driven=28000,
                    fuel_type="Diesel",
                    transmission="Manual",
                    condition="Very Good",
                    city="Mumbai",
                    seller_id=seller.id,
                    dealer_id=dealer.id,
                    is_featured=True,
                    description="Single owner SUV with service history.",
                ),
                Car(
                    title="2022 Maruti Baleno Alpha",
                    brand="Maruti Suzuki",
                    model="Baleno",
                    variant="Alpha",
                    year=2022,
                    price=835000,
                    km_driven=16000,
                    fuel_type="Petrol",
                    transmission="Manual",
                    condition="Excellent",
                    city="Pune",
                    seller_id=seller.id,
                    dealer_id=dealer.id,
                    description="Clean hatchback with insurance valid.",
                ),
            ]
        )
    db.session.commit()


def register_cli(app: Flask) -> None:
    @app.cli.command("init-db")
    def init_db_command():
        db.create_all()
        print("Database tables are ready.")

    @app.cli.command("seed")
    def seed_command():
        db.create_all()
        seed_defaults()
        print("Seed data is ready.")
