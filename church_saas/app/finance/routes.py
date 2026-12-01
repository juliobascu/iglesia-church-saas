from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required, current_user
import csv
from io import StringIO
from datetime import datetime

from ..extensions import db
from ..models import Transaction, TransactionType, Member
from ..forms import TransactionForm

finance_bp = Blueprint("finance", __name__, url_prefix="/finance")


@finance_bp.route("/")
@login_required
def list_transactions():
    txs = (
        Transaction.for_church(current_user.church_id)
        .order_by(Transaction.date.desc(), Transaction.id.desc())
        .all()
    )
    return render_template("finance/list.html", transactions=txs)


@finance_bp.route("/create", methods=["GET", "POST"])
@login_required
def create_transaction():
    form = TransactionForm()
    members = Member.for_church(current_user.church_id).order_by(Member.last_name).all()
    form.member_id.choices = [(0, "---")] + [(m.id, f"{m.first_name} {m.last_name}") for m in members]
    if form.validate_on_submit():
        member_id = form.member_id.data or 0
        tx = Transaction(
            church_id=current_user.church_id,
            type=TransactionType(form.type.data),
            member_id=member_id or None,
            date=form.date.data,
            amount=form.amount.data,
            method=form.method.data,
            reference=form.reference.data or None,
            note=form.note.data or None,
        )
        db.session.add(tx)
        db.session.commit()
        flash("Transacción registrada", "success")
        return redirect(url_for("finance.list_transactions"))
    return render_template("finance/form.html", form=form, transaction=None)


@finance_bp.route("/<int:tx_id>/edit", methods=["GET", "POST"])
@login_required
def edit_transaction(tx_id: int):
    tx = Transaction.for_church(current_user.church_id).filter_by(id=tx_id).first_or_404()
    form = TransactionForm(obj=tx)
    members = Member.for_church(current_user.church_id).order_by(Member.last_name).all()
    form.member_id.choices = [(0, "---")] + [(m.id, f"{m.first_name} {m.last_name}") for m in members]
    if tx.member_id:
        form.member_id.data = tx.member_id
    if form.validate_on_submit():
        tx.type = TransactionType(form.type.data)
        tx.member_id = form.member_id.data or None
        tx.date = form.date.data
        tx.amount = form.amount.data
        tx.method = form.method.data
        tx.reference = form.reference.data or None
        tx.note = form.note.data or None
        db.session.commit()
        flash("Transacción actualizada", "success")
        return redirect(url_for("finance.list_transactions"))
    return render_template("finance/form.html", form=form, transaction=tx)


@finance_bp.route("/<int:tx_id>/delete", methods=["POST"])
@login_required
def delete_transaction(tx_id: int):
    tx = Transaction.for_church(current_user.church_id).filter_by(id=tx_id).first_or_404()
    db.session.delete(tx)
    db.session.commit()
    flash("Transacción eliminada", "success")
    return redirect(url_for("finance.list_transactions"))


@finance_bp.route("/export")
@login_required
def export_transactions():
    start = request.args.get("start")
    end = request.args.get("end")
    query = Transaction.for_church(current_user.church_id)
    if start:
        try:
            start_date = datetime.fromisoformat(start).date()
            query = query.filter(Transaction.date >= start_date)
        except ValueError:
            pass
    if end:
        try:
            end_date = datetime.fromisoformat(end).date()
            query = query.filter(Transaction.date <= end_date)
        except ValueError:
            pass
    txs = query.order_by(Transaction.date.asc()).all()

    si = StringIO()
    writer = csv.writer(si)
    writer.writerow(["id", "tipo", "miembro", "fecha", "monto", "metodo", "referencia", "nota"])
    for t in txs:
        member_name = f"{t.member.first_name} {t.member.last_name}" if t.member else ""
        writer.writerow(
            [
                t.id,
                t.type.value,
                member_name,
                t.date.isoformat(),
                str(t.amount),
                t.method,
                t.reference or "",
                (t.note or "").replace("\n", " "),
            ]
        )
    output = si.getvalue()
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=transacciones.csv"},
    )

