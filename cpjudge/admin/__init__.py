"""Admin blueprint for CPJudge."""
from flask import Blueprint

admin_bp = Blueprint("admin", __name__, url_prefix="/admin", template_folder="../views/templates")

from cpjudge.controllers import admin_controller  # noqa: E402, F401
