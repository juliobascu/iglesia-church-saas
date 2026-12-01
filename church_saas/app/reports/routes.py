from datetime import date

from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func

from ..extensions import db
from ..models import Transaction, Event, Member

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/")
@login_required
def overview():
    today = date.today()
    year = today.year
    month = today.month

    # Ingresos del mes
    income = (
        db.session.query(Transaction.type, func.sum(Transaction.amount).label("total"))
        .filter(
            Transaction.church_id == current_user.church_id,
            func.strftime("%Y", Transaction.date) == str(year),
            func.strftime("%m", Transaction.date) == f"{month:02d}",
        )
        .group_by(Transaction.type)
        .all()
    )

    # Top donantes
    top_donors = (
        db.session.query(
            Member.first_name,
            Member.last_name,
            func.sum(Transaction.amount).label("total"),
        )
        .join(Transaction, Transaction.member_id == Member.id)
        .filter(
            Transaction.church_id == current_user.church_id,
            func.strftime("%Y", Transaction.date) == str(year),
            func.strftime("%m", Transaction.date) == f"{month:02d}",
        )
        .group_by(Member.id)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(5)
        .all()
    )

    # Asistencia por evento
    events_attendance = (
        db.session.query(Event.title, Event.attendance, Event.start_date)
        .filter(
            Event.church_id == current_user.church_id,
            func.strftime("%Y", Event.start_date) == str(year),
            func.strftime("%m", Event.start_date) == f"{month:02d}",
        )
        .all()
    )

    return render_template(
        "reports/overview.html",
        income=income,
        top_donors=top_donors,
        events_attendance=events_attendance,
        year=year,
        month=month,
    )

