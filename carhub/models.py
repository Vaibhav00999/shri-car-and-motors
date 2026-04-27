from datetime import datetime
from enum import Enum
from secrets import token_hex

import bcrypt

from .extensions import db


class Role(str, Enum):
    ADMIN = "admin"
    DEALER = "dealer"
    CUSTOMER = "customer"


class CustomerKind(str, Enum):
    BUYER = "buyer"
    SELLER = "seller"
    BOTH = "both"


class CarStatus(str, Enum):
    AVAILABLE = "available"
    BOOKED = "booked"
    SOLD = "sold"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"
    REFUNDED = "refunded"


class TransactionStatus(str, Enum):
    DRAFT = "draft"
    BOOKED = "booked"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class User(TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=False, default=Role.CUSTOMER.value, index=True)
    phone = db.Column(db.String(30))
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    cars = db.relationship("Car", back_populates="dealer", foreign_keys="Car.dealer_id")
    customer_profile = db.relationship("Customer", back_populates="user", uselist=False)
    notifications = db.relationship("Notification", back_populates="user", cascade="all, delete-orphan")

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def check_password(self, password: str) -> bool:
        if not self.password_hash:
            return False
        return bcrypt.checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))

    @property
    def is_admin(self) -> bool:
        return self.role == Role.ADMIN.value

    @property
    def is_dealer(self) -> bool:
        return self.role == Role.DEALER.value


class Customer(TimestampMixin, db.Model):
    __tablename__ = "customers"
    __table_args__ = (
        db.Index("ix_customers_kind_location", "kind", "city"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    name = db.Column(db.String(140), nullable=False, index=True)
    phone = db.Column(db.String(30), nullable=False, index=True)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    kind = db.Column(db.String(20), nullable=False, default=CustomerKind.BUYER.value, index=True)
    city = db.Column(db.String(80), nullable=False, default="Unspecified", index=True)
    address = db.Column(db.Text, nullable=False, default="")
    notes = db.Column(db.Text, nullable=False, default="")

    user = db.relationship("User", back_populates="customer_profile")
    listed_cars = db.relationship("Car", back_populates="seller", foreign_keys="Car.seller_id")
    purchases = db.relationship(
        "Transaction", back_populates="buyer", foreign_keys="Transaction.buyer_id"
    )


class Car(TimestampMixin, db.Model):
    __tablename__ = "cars"
    __table_args__ = (
        db.Index("ix_cars_search", "brand", "model", "status", "city"),
        db.Index("ix_cars_price_year", "price", "year"),
    )

    id = db.Column(db.Integer, primary_key=True)
    public_id = db.Column(db.String(32), unique=True, default=lambda: token_hex(8), index=True)
    title = db.Column(db.String(160), nullable=False, index=True)
    brand = db.Column(db.String(80), nullable=False, index=True)
    model = db.Column(db.String(100), nullable=False, index=True)
    variant = db.Column(db.String(120), nullable=False, default="")
    year = db.Column(db.Integer, nullable=False, index=True)
    price = db.Column(db.Numeric(12, 2), nullable=False, index=True)
    km_driven = db.Column(db.Integer, nullable=False, default=0)
    fuel_type = db.Column(db.String(40), nullable=False, index=True)
    transmission = db.Column(db.String(40), nullable=False, default="Manual")
    condition = db.Column(db.String(60), nullable=False, default="Good")
    color = db.Column(db.String(60), nullable=False, default="")
    registration_no = db.Column(db.String(40), nullable=False, default="")
    city = db.Column(db.String(80), nullable=False, default="Unspecified", index=True)
    description = db.Column(db.Text, nullable=False, default="")
    status = db.Column(db.String(30), nullable=False, default=CarStatus.AVAILABLE.value, index=True)
    is_featured = db.Column(db.Boolean, default=False, nullable=False)

    dealer_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    seller_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="SET NULL"), nullable=True)

    dealer = db.relationship("User", back_populates="cars", foreign_keys=[dealer_id])
    seller = db.relationship("Customer", back_populates="listed_cars", foreign_keys=[seller_id])
    images = db.relationship(
        "CarImage", back_populates="car", cascade="all, delete-orphan", order_by="CarImage.sort_order"
    )
    transactions = db.relationship("Transaction", back_populates="car")

    @property
    def primary_image_url(self) -> str:
        primary = next((image for image in self.images if image.is_primary), None) or (
            self.images[0] if self.images else None
        )
        return primary.url if primary else "https://images.unsplash.com/photo-1494976388531-d1058494cdd8?auto=format&fit=crop&w=1200&q=80"


class CarImage(TimestampMixin, db.Model):
    __tablename__ = "car_images"

    id = db.Column(db.Integer, primary_key=True)
    car_id = db.Column(db.Integer, db.ForeignKey("cars.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False, default="")
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    is_primary = db.Column(db.Boolean, default=False, nullable=False)

    car = db.relationship("Car", back_populates="images")

    @property
    def url(self) -> str:
        return f"/static/uploads/cars/{self.filename}"


class Transaction(TimestampMixin, db.Model):
    __tablename__ = "transactions"
    __table_args__ = (
        db.Index("ix_transactions_status_payment", "status", "payment_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    invoice_no = db.Column(db.String(40), unique=True, nullable=False, default=lambda: f"INV-{token_hex(4).upper()}")
    car_id = db.Column(db.Integer, db.ForeignKey("cars.id", ondelete="RESTRICT"), nullable=False, index=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)
    seller_id = db.Column(db.Integer, db.ForeignKey("customers.id", ondelete="SET NULL"), nullable=True)
    handled_by_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    sale_price = db.Column(db.Numeric(12, 2), nullable=False)
    advance_amount = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    payment_status = db.Column(db.String(30), nullable=False, default=PaymentStatus.PENDING.value, index=True)
    status = db.Column(db.String(30), nullable=False, default=TransactionStatus.COMPLETED.value, index=True)
    notes = db.Column(db.Text, nullable=False, default="")
    sold_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    invoice_pdf_path = db.Column(db.String(255), nullable=True)
    invoice_pdf_generated_at = db.Column(db.DateTime, nullable=True)

    car = db.relationship("Car", back_populates="transactions")
    buyer = db.relationship("Customer", back_populates="purchases", foreign_keys=[buyer_id])
    seller = db.relationship("Customer", foreign_keys=[seller_id])
    handled_by = db.relationship("User", foreign_keys=[handled_by_id])


class Notification(TimestampMixin, db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    title = db.Column(db.String(160), nullable=False)
    message = db.Column(db.String(280), nullable=False)
    category = db.Column(db.String(40), nullable=False, default="info")
    is_read = db.Column(db.Boolean, default=False, nullable=False, index=True)

    user = db.relationship("User", back_populates="notifications")


class Activity(TimestampMixin, db.Model):
    __tablename__ = "activities"

    id = db.Column(db.Integer, primary_key=True)
    actor_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    verb = db.Column(db.String(120), nullable=False)
    entity_type = db.Column(db.String(80), nullable=False, index=True)
    entity_id = db.Column(db.Integer, nullable=True, index=True)
    metadata_json = db.Column(db.Text, nullable=False, default="{}")

    actor = db.relationship("User")
