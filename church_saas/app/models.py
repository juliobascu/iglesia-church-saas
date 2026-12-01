from datetime import datetime
from enum import Enum

from flask_login import UserMixin
from sqlalchemy import func

from .extensions import db


class RoleEnum(str, Enum):
    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"


class TenantScopedMixin:
    church_id = db.Column(db.Integer, db.ForeignKey("church.id"), nullable=False)

    @classmethod
    def for_church(cls, church_id: int):
        return cls.query.filter_by(church_id=church_id)


class Church(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    logo_path = db.Column(db.String(255))
    primary_color = db.Column(db.String(20), default="#1e293b")
    timezone = db.Column(db.String(64), default="UTC")

    users = db.relationship("User", backref="church", lazy=True)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(RoleEnum), default=RoleEnum.ADMIN, nullable=False)
    church_id = db.Column(db.Integer, db.ForeignKey("church.id"))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def has_role(self, *roles: RoleEnum) -> bool:
        return self.role in roles


class Member(TenantScopedMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rut = db.Column(db.String(50), unique=False)
    first_name = db.Column(db.String(120), nullable=False)
    last_name = db.Column(db.String(120), nullable=False)
    birth_date = db.Column(db.Date)
    gender = db.Column(db.String(10))
    phone = db.Column(db.String(50))
    email = db.Column(db.String(255))
    address = db.Column(db.String(255))
    join_date = db.Column(db.Date)
    status = db.Column(db.String(20), default="activo")
    notes = db.Column(db.Text)

    assignments = db.relationship("MinistryAssignment", backref="member", lazy=True)


class TransactionType(str, Enum):
    TITHE = "diezmo"
    OFFERING = "ofrenda"


class Transaction(TenantScopedMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.Enum(TransactionType), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey("member.id"))
    member = db.relationship("Member")
    date = db.Column(db.Date, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    method = db.Column(db.String(30), nullable=False)  # efectivo/transferencia/otro
    reference = db.Column(db.String(100))
    note = db.Column(db.Text)


class EventType(str, Enum):
    SERVICE = "culto"
    ACTIVITY = "actividad"
    MEETING = "reunion"


class Event(TenantScopedMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(255))
    type = db.Column(db.Enum(EventType), nullable=False)
    responsible_member_id = db.Column(db.Integer, db.ForeignKey("member.id"))
    status = db.Column(db.String(30), default="programado")
    attendance = db.Column(db.Integer)


class Ministry(TenantScopedMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)

    assignments = db.relationship("MinistryAssignment", backref="ministry", lazy=True)


class MinistryAssignment(TenantScopedMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("member.id"), nullable=False)
    ministry_id = db.Column(db.Integer, db.ForeignKey("ministry.id"), nullable=False)
    role_in_ministry = db.Column(db.String(120))
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    active = db.Column(db.Boolean, default=True)


def monthly_income_summary(church_id: int, year: int, month: int):
    return (
        db.session.query(
            Transaction.type,
            func.sum(Transaction.amount).label("total"),
        )
        .filter(
            Transaction.church_id == church_id,
            func.strftime("%Y", Transaction.date) == str(year),
            func.strftime("%m", Transaction.date) == f"{month:02d}",
        )
        .group_by(Transaction.type)
        .all()
    )


def top_donors(church_id: int, year: int, month: int, limit: int = 5):
    return (
        db.session.query(
            Member.first_name,
            Member.last_name,
            func.sum(Transaction.amount).label("total"),
        )
        .join(Transaction, Transaction.member_id == Member.id)
        .filter(
            Transaction.church_id == church_id,
            func.strftime("%Y", Transaction.date) == str(year),
            func.strftime("%m", Transaction.date) == f"{month:02d}",
        )
        .group_by(Member.id)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(limit)
        .all()
    )

