"""Compatibility exports for the production blueprint package."""

from carhub.blueprints.auth import auth_bp
from carhub.blueprints.customers import customers_bp
from carhub.blueprints.dashboard import dashboard_bp
from carhub.blueprints.exports import exports_bp
from carhub.blueprints.inventory import inventory_bp
from carhub.blueprints.transactions import transactions_bp

cars_bp = inventory_bp
