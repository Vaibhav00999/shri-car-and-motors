from sqlalchemy import extract, func
from flask import Blueprint, jsonify, render_template

from ..extensions import db
from ..models import Activity, Car, CarStatus, Customer, Notification, Transaction
from ..security import login_required


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    revenue = db.session.query(func.coalesce(func.sum(Transaction.sale_price), 0)).scalar()
    stats = {
        "customers": Customer.query.count(),
        "cars": Car.query.count(),
        "available": Car.query.filter_by(status=CarStatus.AVAILABLE.value).count(),
        "booked": Car.query.filter_by(status=CarStatus.BOOKED.value).count(),
        "sold": Car.query.filter_by(status=CarStatus.SOLD.value).count(),
        "revenue": revenue,
    }
    latest_cars = Car.query.order_by(Car.created_at.desc()).limit(6).all()
    latest_transactions = Transaction.query.order_by(Transaction.sold_at.desc()).limit(6).all()
    activities = Activity.query.order_by(Activity.created_at.desc()).limit(8).all()
    notifications = Notification.query.order_by(Notification.created_at.desc()).limit(5).all()
    return render_template(
        "dashboard/index.html",
        stats=stats,
        latest_cars=latest_cars,
        latest_transactions=latest_transactions,
        activities=activities,
        notifications=notifications,
    )


@dashboard_bp.route("/dashboard/charts")
@login_required
def charts():
    revenue_rows = (
        db.session.query(extract("month", Transaction.sold_at), func.coalesce(func.sum(Transaction.sale_price), 0))
        .group_by(extract("month", Transaction.sold_at))
        .order_by(extract("month", Transaction.sold_at))
        .all()
    )
    brand_rows = (
        db.session.query(Car.brand, func.count(Car.id))
        .group_by(Car.brand)
        .order_by(func.count(Car.id).desc())
        .limit(6)
        .all()
    )
    return jsonify(
        {
            "revenue": {"labels": [r[0] for r in revenue_rows], "values": [float(r[1]) for r in revenue_rows]},
            "brands": {"labels": [r[0] for r in brand_rows], "values": [r[1] for r in brand_rows]},
        }
    )
