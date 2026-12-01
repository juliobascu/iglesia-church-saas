from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from ..extensions import db
from ..models import Member
from ..forms import MemberForm

members_bp = Blueprint("members", __name__, url_prefix="/members")


@members_bp.route("/")
@login_required
def list_members():
    members = Member.for_church(current_user.church_id).order_by(Member.last_name, Member.first_name).all()
    return render_template("members/list.html", members=members)


@members_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_member():
    form = MemberForm()
    if form.validate_on_submit():
        member = Member(
            church_id=current_user.church_id,
            rut=form.rut.data or None,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            birth_date=form.birth_date.data,
            gender=form.gender.data or None,
            phone=form.phone.data or None,
            email=form.email.data or None,
            address=form.address.data or None,
            join_date=form.join_date.data,
            status=form.status.data,
            notes=form.notes.data or None,
        )
        db.session.add(member)
        db.session.commit()
        flash("Miembro creado correctamente", "success")
        return redirect(url_for("members.list_members"))
    return render_template("members/form.html", form=form, member=None)


@members_bp.route("/<int:member_id>/edit", methods=["GET", "POST"])
@login_required
def edit_member(member_id: int):
    member = Member.for_church(current_user.church_id).filter_by(id=member_id).first_or_404()
    form = MemberForm(obj=member)
    if form.validate_on_submit():
        member.rut = form.rut.data or None
        member.first_name = form.first_name.data
        member.last_name = form.last_name.data
        member.birth_date = form.birth_date.data
        member.gender = form.gender.data or None
        member.phone = form.phone.data or None
        member.email = form.email.data or None
        member.address = form.address.data or None
        member.join_date = form.join_date.data
        member.status = form.status.data
        member.notes = form.notes.data or None
        db.session.commit()
        flash("Miembro actualizado", "success")
        return redirect(url_for("members.list_members"))
    return render_template("members/form.html", form=form, member=member)


@members_bp.route("/<int:member_id>/delete", methods=["POST"])
@login_required
def delete_member(member_id: int):
    member = Member.for_church(current_user.church_id).filter_by(id=member_id).first_or_404()
    db.session.delete(member)
    db.session.commit()
    flash("Miembro eliminado", "success")
    return redirect(url_for("members.list_members"))

