from flask import Blueprint, jsonify, request
from sqlalchemy import text
from sqlalchemy import or_

from ..extensions import db
from ..models import Car, Customer, Transaction
from ..security import login_required


api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


@api_bp.route("/cars")
@login_required
def cars():
    q = request.args.get("q", "").strip()
    query = Car.query
    if q:
        needle = f"%{q}%"
        query = query.filter(or_(Car.title.ilike(needle), Car.brand.ilike(needle), Car.model.ilike(needle), Car.city.ilike(needle)))
    items = query.order_by(Car.created_at.desc()).limit(request.args.get("limit", 25, type=int)).all()
    return jsonify(
        [
            {
                "id": car.id,
                "title": car.title,
                "brand": car.brand,
                "model": car.model,
                "price": float(car.price),
                "status": car.status,
                "city": car.city,
                "image": car.primary_image_url,
            }
            for car in items
        ]
    )


@api_bp.route("/customers")
@login_required
def customers():
    items = Customer.query.order_by(Customer.created_at.desc()).limit(request.args.get("limit", 25, type=int)).all()
    return jsonify(
        [
            {
                "id": customer.id,
                "name": customer.name,
                "email": customer.email,
                "phone": customer.phone,
                "kind": customer.kind,
                "city": customer.city,
            }
            for customer in items
        ]
    )


@api_bp.route("/transactions")
@login_required
def transactions():
    items = Transaction.query.order_by(Transaction.sold_at.desc()).limit(request.args.get("limit", 25, type=int)).all()
    return jsonify(
        [
            {
                "id": transaction.id,
                "invoice_no": transaction.invoice_no,
                "car": transaction.car.title,
                "buyer": transaction.buyer.name,
                "sale_price": float(transaction.sale_price),
                "payment_status": transaction.payment_status,
                "status": transaction.status,
                "invoice_pdf_path": transaction.invoice_pdf_path,
            }
            for transaction in items
        ]
    )


@api_bp.route("/health")
def health():
    db.session.execute(text("select 1"))
    return jsonify({"status": "ok"})
