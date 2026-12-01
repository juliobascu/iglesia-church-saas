from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User, RoleEnum
from ..forms import UserForm
from ..security import roles_required

users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.route("/")
@login_required
def list_users():
    if current_user.role == RoleEnum.SUPERADMIN:
        users = User.query.order_by(User.church_id, User.email).all()
    else:
        users = User.query.filter_by(church_id=current_user.church_id).order_by(User.email).all()
    return render_template("users/list.html", users=users)


@users_bp.route("/create", methods=["GET", "POST"])
@login_required
@roles_required(RoleEnum.SUPERADMIN, RoleEnum.ADMIN)
def create_user():
    form = UserForm()
    if form.validate_on_submit():
        user = User(
            name=form.name.data,
            email=form.email.data.lower().strip(),
            role=RoleEnum(form.role.data),
            church_id=current_user.church_id if current_user.role != RoleEnum.SUPERADMIN else current_user.church_id,
            password_hash=generate_password_hash(form.password.data) if form.password.data else "",
        )
        db.session.add(user)
        db.session.commit()
        flash("Usuario creado", "success")
        return redirect(url_for("users.list_users"))
    return render_template("users/form.html", form=form, user=None)


@users_bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@roles_required(RoleEnum.SUPERADMIN, RoleEnum.ADMIN)
def edit_user(user_id: int):
    if current_user.role == RoleEnum.SUPERADMIN:
        user = User.query.get_or_404(user_id)
    else:
        user = User.query.filter_by(id=user_id, church_id=current_user.church_id).first_or_404()
    form = UserForm(obj=user)
    if form.validate_on_submit():
        user.name = form.name.data
        user.email = form.email.data.lower().strip()
        user.role = RoleEnum(form.role.data)
        if form.password.data:
            user.password_hash = generate_password_hash(form.password.data)
        db.session.commit()
        flash("Usuario actualizado", "success")
        return redirect(url_for("users.list_users"))
    return render_template("users/form.html", form=form, user=user)


@users_bp.route("/<int:user_id>/delete", methods=["POST"])
@login_required
@roles_required(RoleEnum.SUPERADMIN, RoleEnum.ADMIN)
def delete_user(user_id: int):
    if current_user.role == RoleEnum.SUPERADMIN:
        user = User.query.get_or_404(user_id)
    else:
        user = User.query.filter_by(id=user_id, church_id=current_user.church_id).first_or_404()
    if user.id == current_user.id:
        flash("No puedes eliminar tu propio usuario", "danger")
        return redirect(url_for("users.list_users"))
    db.session.delete(user)
    db.session.commit()
    flash("Usuario eliminado", "success")
    return redirect(url_for("users.list_users"))

