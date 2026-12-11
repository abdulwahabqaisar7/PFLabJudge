"""Admin route handlers for CPJudge."""
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from cpjudge.admin import admin_bp
from cpjudge.auth.decorators import admin_required
from cpjudge.auth.forms import ResetTeacherPasswordForm, TeacherAccountForm
from cpjudge.models import AuditLog, Class, User, db


@admin_bp.route("/")
@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    """Lists teacher accounts and provides the create-teacher form."""
    form = TeacherAccountForm()
    teachers = User.query.filter_by(role="teacher").order_by(User.name.asc()).all()
    return render_template("admin/dashboard.html", form=form, teachers=teachers)


@admin_bp.route("/teachers/new", methods=["POST"])
@admin_required
def teacher_new():
    """Creates a new teacher account."""
    form = TeacherAccountForm()
    if not form.validate_on_submit():
        return render_template(
            "admin/dashboard.html",
            form=form,
            teachers=User.query.filter_by(role="teacher").order_by(User.name.asc()).all(),
        )

    username = form.username.data.strip().lower()
    if not username:
        flash("Username is required.", "danger")
        return redirect(url_for("admin.dashboard"))

    existing = User.query.filter(db.func.lower(User.username) == username).first()
    if existing:
        flash("A user with this username already exists.", "danger")
        return redirect(url_for("admin.dashboard"))

    teacher = User(
        username=username,
        name=form.name.data.strip(),
        role="teacher",
        force_password_change=True,
    )
    teacher.set_password(form.password.data)
    db.session.add(teacher)
    db.session.flush()

    AuditLog.log(
        action="create_teacher",
        user_id=current_user.id,
        target_type="user",
        target_id=teacher.id,
        details={"username": teacher.username, "name": teacher.name},
        ip_address=request.remote_addr,
    )
    db.session.commit()
    flash(f"Teacher '{teacher.name}' created successfully.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/teachers/<int:teacher_id>/classes")
@admin_required
def teacher_classes(teacher_id: int):
    """Shows a teacher's classes, assignments, and enrolled student counts."""
    teacher = db.session.get(User, teacher_id)
    if not teacher or not teacher.is_teacher:
        abort(404)

    classes = (
        Class.query.filter_by(teacher_id=teacher.id)
        .order_by(Class.created_at.desc())
        .all()
    )
    reset_password_form = ResetTeacherPasswordForm()
    return render_template(
        "admin/teacher_classes.html",
        teacher=teacher,
        classes=classes,
        reset_password_form=reset_password_form,
    )


@admin_bp.route("/teachers/<int:teacher_id>/password", methods=["POST"])
@admin_required
def reset_teacher_password(teacher_id: int):
    """Resets a teacher password and requires the teacher to change it next login."""
    teacher = db.session.get(User, teacher_id)
    if not teacher or not teacher.is_teacher:
        abort(404)

    form = ResetTeacherPasswordForm()
    if not form.validate_on_submit():
        for errors in form.errors.values():
            for error in errors:
                flash(error, "danger")
        return redirect(url_for("admin.teacher_classes", teacher_id=teacher.id))

    teacher.set_password(form.new_password.data)
    teacher.force_password_change = True
    AuditLog.log(
        action="reset_teacher_password",
        user_id=current_user.id,
        target_type="user",
        target_id=teacher.id,
        details={"username": teacher.username, "force_password_change": True},
        ip_address=request.remote_addr,
    )
    db.session.commit()
    flash(f"Password reset for teacher '{teacher.name}'. They must change it on next login.", "success")
    return redirect(url_for("admin.teacher_classes", teacher_id=teacher.id))
