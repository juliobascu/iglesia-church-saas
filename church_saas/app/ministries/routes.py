from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from ..extensions import db
from ..models import Ministry, MinistryAssignment, Member
from ..forms import MinistryForm, MinistryAssignmentForm

ministries_bp = Blueprint("ministries", __name__, url_prefix="/ministries")


@ministries_bp.route("/")
@login_required
def list_ministries():
    ministries = Ministry.for_church(current_user.church_id).order_by(Ministry.name).all()
    return render_template("ministries/list.html", ministries=ministries)


@ministries_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_ministry():
    form = MinistryForm()
    if form.validate_on_submit():
        m = Ministry(
            church_id=current_user.church_id,
            name=form.name.data,
            description=form.description.data or None,
        )
        db.session.add(m)
        db.session.commit()
        flash("Ministerio creado", "success")
        return redirect(url_for("ministries.list_ministries"))
    return render_template("ministries/form.html", form=form, ministry=None)


@ministries_bp.route("/<int:ministry_id>/edit", methods=["GET", "POST"])
@login_required
def edit_ministry(ministry_id: int):
    ministry = Ministry.for_church(current_user.church_id).filter_by(id=ministry_id).first_or_404()
    form = MinistryForm(obj=ministry)
    if form.validate_on_submit():
        ministry.name = form.name.data
        ministry.description = form.description.data or None
        db.session.commit()
        flash("Ministerio actualizado", "success")
        return redirect(url_for("ministries.list_ministries"))
    return render_template("ministries/form.html", form=form, ministry=ministry)


@ministries_bp.route("/<int:ministry_id>/delete", methods=["POST"])
@login_required
def delete_ministry(ministry_id: int):
    ministry = Ministry.for_church(current_user.church_id).filter_by(id=ministry_id).first_or_404()
    db.session.delete(ministry)
    db.session.commit()
    flash("Ministerio eliminado", "success")
    return redirect(url_for("ministries.list_ministries"))


@ministries_bp.route("/assignments")
@login_required
def list_assignments():
    assignments = MinistryAssignment.for_church(current_user.church_id).all()
    return render_template("ministries/assignments_list.html", assignments=assignments)


@ministries_bp.route("/assignments/create", methods=["GET", "POST"])
@login_required
def create_assignment():
    form = MinistryAssignmentForm()
    members = Member.for_church(current_user.church_id).order_by(Member.last_name).all()
    ministries = Ministry.for_church(current_user.church_id).order_by(Ministry.name).all()
    form.member_id.choices = [(m.id, f"{m.first_name} {m.last_name}") for m in members]
    form.ministry_id.choices = [(m.id, m.name) for m in ministries]
    if form.validate_on_submit():
        a = MinistryAssignment(
            church_id=current_user.church_id,
            member_id=form.member_id.data,
            ministry_id=form.ministry_id.data,
            role_in_ministry=form.role_in_ministry.data or None,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            active=form.active.data,
        )
        db.session.add(a)
        db.session.commit()
        flash("Asignación creada", "success")
        return redirect(url_for("ministries.list_assignments"))
    return render_template("ministries/assignments_form.html", form=form, assignment=None)


@ministries_bp.route("/assignments/<int:assignment_id>/edit", methods=["GET", "POST"])
@login_required
def edit_assignment(assignment_id: int):
    assignment = (
        MinistryAssignment.for_church(current_user.church_id)
        .filter_by(id=assignment_id)
        .first_or_404()
    )
    form = MinistryAssignmentForm(obj=assignment)
    members = Member.for_church(current_user.church_id).order_by(Member.last_name).all()
    ministries = Ministry.for_church(current_user.church_id).order_by(Ministry.name).all()
    form.member_id.choices = [(m.id, f"{m.first_name} {m.last_name}") for m in members]
    form.ministry_id.choices = [(m.id, m.name) for m in ministries]
    if form.validate_on_submit():
        assignment.member_id = form.member_id.data
        assignment.ministry_id = form.ministry_id.data
        assignment.role_in_ministry = form.role_in_ministry.data or None
        assignment.start_date = form.start_date.data
        assignment.end_date = form.end_date.data
        assignment.active = form.active.data
        db.session.commit()
        flash("Asignación actualizada", "success")
        return redirect(url_for("ministries.list_assignments"))
    return render_template("ministries/assignments_form.html", form=form, assignment=assignment)


@ministries_bp.route("/assignments/<int:assignment_id>/delete", methods=["POST"])
@login_required
def delete_assignment(assignment_id: int):
    assignment = (
        MinistryAssignment.for_church(current_user.church_id)
        .filter_by(id=assignment_id)
        .first_or_404()
    )
    db.session.delete(assignment)
    db.session.commit()
    flash("Asignación eliminada", "success")
    return redirect(url_for("ministries.list_assignments"))

