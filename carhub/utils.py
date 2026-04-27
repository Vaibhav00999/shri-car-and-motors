import json
from pathlib import Path
from secrets import token_hex

from flask import current_app, g
from werkzeug.utils import secure_filename

from .extensions import db
from .models import Activity, Notification


def money(value) -> str:
    return f"INR {float(value or 0):,.0f}"


def allowed_image(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]


def save_uploaded_image(file_storage) -> tuple[str, str] | None:
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_image(file_storage.filename):
        raise ValueError("Only PNG, JPG, JPEG and WEBP images are allowed.")

    upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
    upload_dir.mkdir(parents=True, exist_ok=True)
    original_name = secure_filename(file_storage.filename)
    extension = original_name.rsplit(".", 1)[1].lower()
    filename = f"{token_hex(12)}.{extension}"
    file_storage.save(upload_dir / filename)
    return filename, original_name


def log_activity(verb: str, entity_type: str, entity_id: int | None = None, **metadata) -> None:
    db.session.add(
        Activity(
            actor_id=getattr(g.get("user", None), "id", None),
            verb=verb,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata_json=json.dumps(metadata),
        )
    )


def notify(title: str, message: str, user_id: int | None = None, category: str = "info") -> None:
    db.session.add(Notification(user_id=user_id, title=title, message=message, category=category))


def paginate_query(query, page: int, per_page: int):
    page = max(page, 1)
    return query.paginate(page=page, per_page=per_page, error_out=False)
