from datetime import datetime, timedelta

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from flask_limiter.util import get_remote_address

from ..extensions import db, limiter
from ..models import User, Church, RoleEnum
from ..forms import LoginForm

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5/minute", key_func=get_remote_address)
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        church_code = (form.church_code.data or "").strip()
        password = form.password.data

        # Buscar solo por email; la relación con iglesia se usa después
        user = User.query.filter_by(email=email).first()
        if not user or not user.is_active:
            flash("Credenciales inválidas", "danger")
            return render_template("auth/login.html", form=form)

        # Para SUPERADMIN, el código de iglesia puede ir vacío o ignorarse
        if user.role != RoleEnum.SUPERADMIN:
            if not church_code or not user.church or user.church.code != church_code:
                flash("La iglesia seleccionada no coincide con el usuario", "danger")
                return render_template("auth/login.html", form=form)

        if not check_password_hash(user.password_hash, password):
            flash("Credenciales inválidas", "danger")
            return render_template("auth/login.html", form=form)

        login_user(user, remember=form.remember.data, duration=timedelta(hours=8))
        return redirect(url_for("index"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada correctamente", "success")
    return redirect(url_for("auth.login"))

