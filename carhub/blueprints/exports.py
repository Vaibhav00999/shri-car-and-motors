import csv
import io

from flask import Blueprint, Response

from ..models import Car, Customer, Transaction
from ..security import login_required, roles_required


exports_bp = Blueprint("exports", __name__, url_prefix="/exports")


@exports_bp.route("/customers.csv")
@login_required
@roles_required("admin", "dealer")
def customers_csv():
    rows = [
        [customer.id, customer.name, customer.phone, customer.email, customer.kind, customer.city, customer.address]
        for customer in Customer.query.order_by(Customer.created_at.desc()).all()
    ]
    return _csv_response(
        "customers.csv",
        ["ID", "Name", "Phone", "Email", "Type", "City", "Address"],
        rows,
    )


@exports_bp.route("/cars.csv")
@login_required
@roles_required("admin", "dealer")
def cars_csv():
    rows = [
        [
            car.id,
            car.title,
            car.brand,
            car.model,
            car.year,
            car.price,
            car.km_driven,
            car.fuel_type,
            car.status,
            car.city,
            car.seller.name if car.seller else "",
        ]
        for car in Car.query.order_by(Car.created_at.desc()).all()
    ]
    return _csv_response(
        "cars.csv",
        ["ID", "Title", "Brand", "Model", "Year", "Price", "KM Driven", "Fuel", "Status", "City", "Seller"],
        rows,
    )


@exports_bp.route("/transactions.csv")
@login_required
@roles_required("admin", "dealer")
def transactions_csv():
    rows = [
        [
            transaction.invoice_no,
            transaction.buyer.name,
            transaction.car.title,
            transaction.sale_price,
            transaction.payment_status,
            transaction.status,
            transaction.sold_at.strftime("%Y-%m-%d"),
            transaction.invoice_pdf_path or "",
        ]
        for transaction in Transaction.query.order_by(Transaction.sold_at.desc()).all()
    ]
    return _csv_response(
        "transactions.csv",
        ["Invoice", "Buyer", "Car", "Sale Price", "Payment", "Status", "Sold At", "PDF Path"],
        rows,
    )


def _csv_response(filename: str, headers: list[str], rows: list[list]) -> Response:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(headers)
    writer.writerows(rows)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
