"""Authentication module for CPJudge."""
from flask import Blueprint

auth_bp = Blueprint("auth", __name__, url_prefix="/auth", template_folder="../views/templates")

from cpjudge.controllers import auth_controller  # noqa: E402, F401
