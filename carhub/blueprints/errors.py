from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for

from ..extensions import db


errors_bp = Blueprint("errors", __name__)


@errors_bp.app_errorhandler(400)
@errors_bp.app_errorhandler(403)
@errors_bp.app_errorhandler(404)
def page_error(error):
    if request.path.startswith("/api/"):
        return jsonify({"ok": False, "error": getattr(error, "description", "Request failed")}), error.code
    return render_template("errors/error.html", error=error), error.code


@errors_bp.app_errorhandler(ValueError)
def validation_error(error):
    db.session.rollback()
    if request.path.startswith("/api/") or request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"ok": False, "error": str(error)}), 400
    flash(str(error), "error")
    return redirect(request.referrer or url_for("dashboard.index"))


@errors_bp.app_errorhandler(Exception)
def server_error(error):
    db.session.rollback()
    current_app.logger.exception("Unhandled application error: %s", error)
    if request.path.startswith("/api/") or request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"ok": False, "error": "Unexpected server error"}), 500
    return render_template("errors/error.html", error=error), 500
