from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from flask import Blueprint, current_app, flash, g, jsonify, redirect, render_template, request, send_from_directory, url_for

from ..extensions import db
from ..models import Car, CarStatus, Customer, CustomerKind, PaymentStatus, Transaction, TransactionStatus
from ..pdf import generate_invoice_pdf
from ..security import login_required, roles_required
from ..utils import log_activity, notify


transactions_bp = Blueprint("transactions", __name__, url_prefix="/transactions")


@transactions_bp.route("")
@transactions_bp.route("/")
@login_required
def index():
    transactions = Transaction.query.order_by(Transaction.sold_at.desc()).all()
    buyers = Customer.query.filter(Customer.kind.in_([CustomerKind.BUYER.value, CustomerKind.BOTH.value])).order_by(Customer.name).all()
    cars = Car.query.filter(Car.status.in_([CarStatus.AVAILABLE.value, CarStatus.BOOKED.value])).order_by(Car.created_at.desc()).all()
    return render_template(
        "transactions/index.html",
        transactions=transactions,
        buyers=buyers,
        cars=cars,
        payments=PaymentStatus,
        statuses=TransactionStatus,
    )


@transactions_bp.route("/create", methods=["POST"])
@login_required
@roles_required("admin", "dealer")
def create():
    buyer_id = request.form.get("buyer_id", type=int)
    car_id = request.form.get("car_id", type=int)
    try:
        sale_price = Decimal(request.form.get("sale_price", "0"))
        advance_amount = Decimal(request.form.get("advance_amount", "0") or "0")
    except InvalidOperation as exc:
        raise ValueError("Sale price and advance amount must be valid numbers.") from exc
    payment_status = request.form.get("payment_status", PaymentStatus.PENDING.value)
    status = request.form.get("status", TransactionStatus.COMPLETED.value)

    if sale_price <= 0:
        raise ValueError("Sale price must be greater than zero.")
    if advance_amount < 0 or advance_amount > sale_price:
        raise ValueError("Advance amount must be between zero and the sale price.")
    if payment_status not in {item.value for item in PaymentStatus}:
        raise ValueError("Invalid payment status.")
    if status not in {item.value for item in TransactionStatus}:
        raise ValueError("Invalid transaction status.")

    buyer = Customer.query.get_or_404(buyer_id)
    car = Car.query.get_or_404(car_id)
    if buyer.kind not in {CustomerKind.BUYER.value, CustomerKind.BOTH.value}:
        raise ValueError("Selected customer must be a buyer.")
    if car.status == CarStatus.SOLD.value:
        raise ValueError("This car is already sold.")

    sold_at_raw = request.form.get("sold_at", "")
    sold_at = datetime.strptime(sold_at_raw, "%Y-%m-%d") if sold_at_raw else datetime.utcnow()

    transaction = Transaction(
        car_id=car.id,
        buyer_id=buyer.id,
        seller_id=car.seller_id,
        handled_by_id=g.user.id,
        sale_price=sale_price,
        advance_amount=advance_amount,
        payment_status=payment_status,
        status=status,
        notes=request.form.get("notes", "").strip(),
        sold_at=sold_at,
    )
    if status == TransactionStatus.COMPLETED.value:
        car.status = CarStatus.SOLD.value
    elif status == TransactionStatus.BOOKED.value:
        car.status = CarStatus.BOOKED.value
    else:
        car.status = CarStatus.AVAILABLE.value
    db.session.add(transaction)
    db.session.flush()
    if status == TransactionStatus.COMPLETED.value:
        transaction.invoice_pdf_path = generate_invoice_pdf(transaction)
        transaction.invoice_pdf_generated_at = datetime.utcnow()
    log_activity("created transaction", "transaction", None, car=car.title, buyer=buyer.name)
    notify("Car sold", f"{car.title} was sold to {buyer.name}.", category="sales")
    db.session.commit()
    return _done("Transaction recorded and inventory updated.", "transactions.index")


@transactions_bp.route("/<int:transaction_id>/invoice")
@login_required
def invoice(transaction_id):
    transaction = Transaction.query.get_or_404(transaction_id)
    return render_template("transactions/invoice.html", transaction=transaction)


@transactions_bp.route("/<int:transaction_id>/generate-pdf", methods=["POST"])
@login_required
@roles_required("admin", "dealer")
def generate_pdf(transaction_id):
    transaction = Transaction.query.get_or_404(transaction_id)
    transaction.invoice_pdf_path = generate_invoice_pdf(transaction)
    transaction.invoice_pdf_generated_at = datetime.utcnow()
    log_activity("generated invoice PDF", "transaction", transaction.id, invoice=transaction.invoice_no)
    db.session.commit()
    return _done("Invoice PDF generated.", "transactions.index")


@transactions_bp.route("/<int:transaction_id>/download-pdf")
@login_required
def download_pdf(transaction_id):
    transaction = Transaction.query.get_or_404(transaction_id)
    pdf_dir = Path(current_app.config["PDF_FOLDER"])
    filename = transaction.invoice_pdf_path.split("/")[-1] if transaction.invoice_pdf_path else ""
    if not transaction.invoice_pdf_path or not (pdf_dir / filename).exists():
        transaction.invoice_pdf_path = generate_invoice_pdf(transaction)
        transaction.invoice_pdf_generated_at = datetime.utcnow()
        db.session.commit()
        filename = transaction.invoice_pdf_path.split("/")[-1]

    return send_from_directory(str(pdf_dir), filename, as_attachment=True, download_name=filename)


def _done(message: str, endpoint: str):
    flash(message, "success")
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"ok": True, "message": message})
    return redirect(url_for(endpoint))
