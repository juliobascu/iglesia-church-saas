from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import Church, User, RoleEnum
from ..forms import SettingsForm, TenantAdminForm
from ..security import roles_required

tenants_bp = Blueprint("tenants", __name__, url_prefix="/tenants")


@tenants_bp.route("/")
@login_required
@roles_required(RoleEnum.SUPERADMIN)
def list_tenants():
    churches = Church.query.order_by(Church.name).all()
    return render_template("tenants/list.html", churches=churches)


@tenants_bp.route("/create", methods=["GET", "POST"])
@login_required
@roles_required(RoleEnum.SUPERADMIN)
def create_tenant():
    church_form = SettingsForm()
    admin_form = TenantAdminForm()
    if church_form.validate_on_submit() and admin_form.validate_on_submit():
        church = Church(
            name=church_form.name.data,
            code=church_form.code.data,
            timezone=church_form.timezone.data or "UTC",
            primary_color=church_form.primary_color.data or "#1e293b",
        )
        db.session.add(church)
        db.session.flush()

        admin = User(
            name=admin_form.name.data,
            email=admin_form.email.data.lower().strip(),
            role=RoleEnum.ADMIN,
            church_id=church.id,
            password_hash=generate_password_hash(admin_form.password.data),
        )
        db.session.add(admin)
        db.session.commit()
        flash("Iglesia creada con su administrador", "success")
        return redirect(url_for("tenants.list_tenants"))
    return render_template("tenants/create.html", church_form=church_form, admin_form=admin_form)

