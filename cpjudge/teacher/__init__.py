"""Teacher blueprint for CPJudge."""
from flask import Blueprint

teacher_bp = Blueprint("teacher", __name__, url_prefix="/teacher", template_folder="../views/templates")

from cpjudge.controllers import teacher_controller  # noqa: E402, F401
