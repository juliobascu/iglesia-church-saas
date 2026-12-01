from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from ..extensions import db
from ..models import Event, EventType, Member
from ..forms import EventForm

events_bp = Blueprint("events", __name__, url_prefix="/events")


@events_bp.route("/")
@login_required
def list_events():
    events = Event.for_church(current_user.church_id).order_by(Event.start_date.desc()).all()
    return render_template("events/list.html", events=events)


@events_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_event():
    form = EventForm()
    members = Member.for_church(current_user.church_id).order_by(Member.last_name).all()
    form.responsible_member_id.choices = [(0, "---")] + [
        (m.id, f"{m.first_name} {m.last_name}") for m in members
    ]
    if form.validate_on_submit():
        evt = Event(
            church_id=current_user.church_id,
            title=form.title.data,
            description=form.description.data or None,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            location=form.location.data or None,
            type=EventType(form.type.data),
            responsible_member_id=form.responsible_member_id.data or None,
            status=form.status.data or "programado",
            attendance=form.attendance.data or None,
        )
        db.session.add(evt)
        db.session.commit()
        flash("Evento creado", "success")
        return redirect(url_for("events.list_events"))
    return render_template("events/form.html", form=form, event=None)


@events_bp.route("/<int:event_id>/edit", methods=["GET", "POST"])
@login_required
def edit_event(event_id: int):
    evt = Event.for_church(current_user.church_id).filter_by(id=event_id).first_or_404()
    form = EventForm(obj=evt)
    members = Member.for_church(current_user.church_id).order_by(Member.last_name).all()
    form.responsible_member_id.choices = [(0, "---")] + [
        (m.id, f"{m.first_name} {m.last_name}") for m in members
    ]
    if evt.responsible_member_id:
        form.responsible_member_id.data = evt.responsible_member_id
    if form.validate_on_submit():
        evt.title = form.title.data
        evt.description = form.description.data or None
        evt.start_date = form.start_date.data
        evt.end_date = form.end_date.data
        evt.location = form.location.data or None
        evt.type = EventType(form.type.data)
        evt.responsible_member_id = form.responsible_member_id.data or None
        evt.status = form.status.data or "programado"
        evt.attendance = form.attendance.data or None
        db.session.commit()
        flash("Evento actualizado", "success")
        return redirect(url_for("events.list_events"))
    return render_template("events/form.html", form=form, event=evt)


@events_bp.route("/<int:event_id>/delete", methods=["POST"])
@login_required
def delete_event(event_id: int):
    evt = Event.for_church(current_user.church_id).filter_by(id=event_id).first_or_404()
    db.session.delete(evt)
    db.session.commit()
    flash("Evento eliminado", "success")
    return redirect(url_for("events.list_events"))

