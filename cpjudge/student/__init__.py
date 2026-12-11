"""Student blueprint for CPJudge."""
from flask import Blueprint

student_bp = Blueprint("student", __name__, url_prefix="/student", template_folder="../views/templates")

from cpjudge.controllers import student_controller  # noqa: E402, F401
