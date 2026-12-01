import os
from pathlib import Path

from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user

from ..extensions import db
from ..models import Church
from ..forms import SettingsForm

settings_bp = Blueprint("settings", __name__, url_prefix="/settings")


def allowed_logo(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config.get("ALLOWED_LOGO_EXTENSIONS", set())


@settings_bp.route("/", methods=["GET", "POST"])
@login_required
def church_settings():
    church = Church.query.get_or_404(current_user.church_id)
    form = SettingsForm(obj=church)
    if form.validate_on_submit():
        church.name = form.name.data
        church.code = form.code.data
        church.timezone = form.timezone.data or "UTC"
        church.primary_color = form.primary_color.data or "#1e293b"

        file = request.files.get("logo")
        if file and file.filename:
            if not allowed_logo(file.filename):
                flash("Formato de logo no permitido", "danger")
                return render_template("settings/index.html", form=form, church=church)
            upload_folder = Path(current_app.config["UPLOAD_FOLDER"]) / str(church.id)
            upload_folder.mkdir(parents=True, exist_ok=True)
            ext = file.filename.rsplit(".", 1)[1].lower()
            filename = f"logo.{ext}"
            filepath = upload_folder / filename
            file.save(filepath)
            church.logo_path = f"uploads/{church.id}/{filename}"

        db.session.commit()
        flash("Configuración actualizada", "success")
        return redirect(url_for("settings.church_settings"))
    return render_template("settings/index.html", form=form, church=church)

