from decimal import Decimal, InvalidOperation

from flask import Blueprint, flash, g, jsonify, redirect, render_template, request, url_for
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import Car, CarImage, CarStatus, Customer, CustomerKind
from ..security import login_required, roles_required
from ..utils import log_activity, notify, paginate_query, save_uploaded_image


inventory_bp = Blueprint("inventory", __name__, url_prefix="/cars")


@inventory_bp.route("")
@inventory_bp.route("/")
@login_required
def index():
    page = request.args.get("page", 1, type=int)
    q = request.args.get("q", "").strip()
    brand = request.args.get("brand", "").strip()
    fuel_type = request.args.get("fuel_type", "").strip()
    city = request.args.get("city", "").strip()
    status = request.args.get("status", "").strip()
    sort = request.args.get("sort", "newest").strip()
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)

    query = Car.query
    if q:
        needle = f"%{q}%"
        query = query.filter(or_(Car.title.ilike(needle), Car.brand.ilike(needle), Car.model.ilike(needle), Car.city.ilike(needle)))
    if brand:
        query = query.filter(Car.brand == brand)
    if fuel_type:
        query = query.filter(Car.fuel_type == fuel_type)
    if city:
        query = query.filter(Car.city == city)
    if status:
        query = query.filter(Car.status == status)
    if min_price is not None:
        query = query.filter(Car.price >= min_price)
    if max_price is not None:
        query = query.filter(Car.price <= max_price)

    sort_map = {
        "price_low": Car.price.asc(),
        "price_high": Car.price.desc(),
        "year": Car.year.desc(),
        "newest": Car.created_at.desc(),
    }
    query = query.order_by(sort_map.get(sort, Car.created_at.desc()))

    pagination = paginate_query(query, page, 9)
    sellers = Customer.query.filter(Customer.kind.in_([CustomerKind.SELLER.value, CustomerKind.BOTH.value])).order_by(Customer.name).all()
    brands = [row[0] for row in db.session.query(Car.brand).distinct().order_by(Car.brand).all()]
    cities = [row[0] for row in db.session.query(Car.city).distinct().order_by(Car.city).all()]
    fuels = [row[0] for row in db.session.query(Car.fuel_type).distinct().order_by(Car.fuel_type).all()]
    return render_template(
        "inventory/index.html",
        pagination=pagination,
        sellers=sellers,
        brands=brands,
        cities=cities,
        fuels=fuels,
        statuses=CarStatus,
        filters=request.args,
    )


@inventory_bp.route("/create", methods=["POST"])
@login_required
@roles_required("admin", "dealer")
def create():
    car = Car(**_car_payload())
    car.dealer_id = g.user.id
    db.session.add(car)
    db.session.flush()
    _attach_images(car)
    log_activity("listed car", "car", car.id, title=car.title)
    notify("New inventory listed", f"{car.title} is now available in {car.city}.", category="inventory")
    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        raise ValueError("Car could not be saved because one of the linked records is invalid.") from exc
    return _done("Car added to inventory.", "inventory.index")


@inventory_bp.route("/<int:car_id>/update", methods=["POST"])
@login_required
@roles_required("admin", "dealer")
def update(car_id):
    car = Car.query.get_or_404(car_id)
    for key, value in _car_payload().items():
        setattr(car, key, value)
    _attach_images(car)
    log_activity("updated car", "car", car.id, title=car.title)
    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        raise ValueError("Car update failed because one of the linked records is invalid.") from exc
    return _done("Car updated.", "inventory.index")


@inventory_bp.route("/<int:car_id>/delete", methods=["POST"])
@login_required
@roles_required("admin", "dealer")
def delete(car_id):
    car = Car.query.get_or_404(car_id)
    db.session.delete(car)
    log_activity("deleted car", "car", car.id, title=car.title)
    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        raise ValueError("This car cannot be deleted because it is linked to a transaction.") from exc
    return _done("Car removed.", "inventory.index")


def _car_payload() -> dict:
    required = ["title", "brand", "model", "year", "price", "km_driven", "fuel_type", "condition", "city", "status"]
    data = {field: request.form.get(field, "").strip() for field in required}
    missing = [field for field, value in data.items() if not value]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")
    if data["status"] not in {status.value for status in CarStatus}:
        raise ValueError("Invalid car status.")

    try:
        year = int(data["year"])
        price = Decimal(data["price"])
        km_driven = int(data["km_driven"])
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Year, price, and KM driven must be valid numbers.") from exc

    if year < 1980 or year > 2100:
        raise ValueError("Enter a realistic manufacturing year.")
    if price <= 0:
        raise ValueError("Price must be greater than zero.")
    if km_driven < 0:
        raise ValueError("KM driven cannot be negative.")

    seller_id = request.form.get("seller_id", type=int)
    if seller_id:
        seller = Customer.query.get(seller_id)
        if not seller or seller.kind not in {CustomerKind.SELLER.value, CustomerKind.BOTH.value}:
            raise ValueError("Selected owner must be a seller.")

    return {
        "title": data["title"],
        "brand": data["brand"],
        "model": data["model"],
        "variant": request.form.get("variant", "").strip(),
        "year": year,
        "price": price,
        "km_driven": km_driven,
        "fuel_type": data["fuel_type"],
        "transmission": request.form.get("transmission", "Manual").strip(),
        "condition": data["condition"],
        "color": request.form.get("color", "").strip(),
        "registration_no": request.form.get("registration_no", "").strip(),
        "city": data["city"],
        "description": request.form.get("description", "").strip(),
        "status": data["status"],
        "seller_id": seller_id,
        "is_featured": bool(request.form.get("is_featured")),
    }


def _attach_images(car: Car) -> None:
    files = request.files.getlist("images")
    if not files:
        single = request.files.get("image")
        files = [single] if single else []

    existing_count = len(car.images)
    for index, file_storage in enumerate(files):
        saved = save_uploaded_image(file_storage)
        if not saved:
            continue
        filename, original_name = saved
        car.images.append(
            CarImage(
                filename=filename,
                original_name=original_name,
                sort_order=existing_count + index,
                is_primary=existing_count == 0 and index == 0,
            )
        )


def _done(message: str, endpoint: str):
    flash(message, "success")
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"ok": True, "message": message})
    return redirect(url_for(endpoint))
