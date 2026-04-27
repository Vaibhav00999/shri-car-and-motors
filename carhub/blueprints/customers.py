from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Customer, CustomerKind
from ..security import login_required
from ..utils import log_activity, paginate_query


customers_bp = Blueprint("customers", __name__, url_prefix="/customers")


@customers_bp.route("")
@customers_bp.route("/")
@login_required
def index():
    page = request.args.get("page", 1, type=int)
    q = request.args.get("q", "").strip()
    kind = request.args.get("kind", "").strip()

    query = Customer.query.order_by(Customer.created_at.desc())
    if q:
        needle = f"%{q}%"
        query = query.filter(or_(Customer.name.ilike(needle), Customer.email.ilike(needle), Customer.phone.ilike(needle), Customer.city.ilike(needle)))
    if kind:
        query = query.filter(Customer.kind == kind)

    pagination = paginate_query(query, page, 10)
    return render_template("customers/index.html", pagination=pagination, q=q, kind=kind, kinds=CustomerKind)


@customers_bp.route("/create", methods=["POST"])
@login_required
def create():
    customer = Customer(**_customer_payload())
    db.session.add(customer)
    log_activity("created customer", "customer", None, name=customer.name)
    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        raise ValueError("A customer with this email already exists.") from exc
    return _done("Customer saved successfully.", "customers.index")


@customers_bp.route("/<int:customer_id>/update", methods=["POST"])
@login_required
def update(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    for key, value in _customer_payload().items():
        setattr(customer, key, value)
    log_activity("updated customer", "customer", customer.id, name=customer.name)
    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        raise ValueError("Another customer is already using this email.") from exc
    return _done("Customer updated.", "customers.index")


@customers_bp.route("/<int:customer_id>/delete", methods=["POST"])
@login_required
def delete(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    log_activity("deleted customer", "customer", customer.id, name=customer.name)
    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        raise ValueError("This customer cannot be deleted because it is linked to transactions.") from exc
    return _done("Customer deleted.", "customers.index")


def _customer_payload() -> dict:
    required = ["name", "phone", "email", "kind", "city", "address"]
    data = {field: request.form.get(field, "").strip() for field in required}
    missing = [field for field, value in data.items() if not value]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")
    if data["kind"] not in {kind.value for kind in CustomerKind}:
        raise ValueError("Invalid customer type.")
    if "@" not in data["email"]:
        raise ValueError("Enter a valid customer email address.")
    data["email"] = data["email"].lower()
    data["notes"] = request.form.get("notes", "").strip()
    return data


def _done(message: str, endpoint: str):
    flash(message, "success")
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"ok": True, "message": message})
    return redirect(url_for(endpoint))
