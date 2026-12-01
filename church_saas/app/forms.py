from datetime import date

from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    BooleanField,
    SubmitField,
    SelectField,
    TextAreaField,
    DateField,
    DecimalField,
    IntegerField,
)
from wtforms.validators import DataRequired, Email, Length, Optional, NumberRange


class LoginForm(FlaskForm):
    church_code = StringField("Código de iglesia", validators=[Optional(), Length(max=50)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField("Contraseña", validators=[DataRequired(), Length(min=6, max=128)])
    remember = BooleanField("Recordarme")
    submit = SubmitField("Entrar")


class MemberForm(FlaskForm):
    rut = StringField("RUT/Identificador", validators=[Optional(), Length(max=50)])
    first_name = StringField("Nombres", validators=[DataRequired(), Length(max=120)])
    last_name = StringField("Apellidos", validators=[DataRequired(), Length(max=120)])
    birth_date = DateField("Fecha de nacimiento", validators=[Optional()])
    gender = SelectField(
        "Sexo",
        choices=[("", "Seleccionar"), ("M", "Masculino"), ("F", "Femenino"), ("O", "Otro")],
        validators=[Optional()],
    )
    phone = StringField("Teléfono", validators=[Optional(), Length(max=50)])
    email = StringField("Email", validators=[Optional(), Email(), Length(max=255)])
    address = StringField("Dirección", validators=[Optional(), Length(max=255)])
    join_date = DateField("Fecha de ingreso", validators=[Optional()], default=date.today)
    status = SelectField(
        "Estado",
        choices=[("activo", "Activo"), ("inactivo", "Inactivo")],
        validators=[DataRequired()],
        default="activo",
    )
    notes = TextAreaField("Notas", validators=[Optional(), Length(max=2000)])
    submit = SubmitField("Guardar")


class TransactionForm(FlaskForm):
    type = SelectField(
        "Tipo",
        choices=[("diezmo", "Diezmo"), ("ofrenda", "Ofrenda")],
        validators=[DataRequired()],
    )
    member_id = SelectField("Miembro", coerce=int, choices=[(0, "---")], validators=[Optional()])
    date = DateField("Fecha", validators=[DataRequired()], default=date.today)
    amount = DecimalField("Monto", validators=[DataRequired(), NumberRange(min=0.01)], places=2)
    method = SelectField(
        "Método",
        choices=[("efectivo", "Efectivo"), ("transferencia", "Transferencia"), ("otro", "Otro")],
        validators=[DataRequired()],
    )
    reference = StringField("Referencia", validators=[Optional(), Length(max=100)])
    note = TextAreaField("Observación", validators=[Optional(), Length(max=2000)])
    submit = SubmitField("Guardar")


class EventForm(FlaskForm):
    title = StringField("Título", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Descripción", validators=[Optional(), Length(max=2000)])
    start_date = DateField("Fecha inicio", validators=[DataRequired()])
    end_date = DateField("Fecha fin", validators=[DataRequired()])
    location = StringField("Lugar", validators=[Optional(), Length(max=255)])
    type = SelectField(
        "Tipo",
        choices=[("culto", "Culto"), ("actividad", "Actividad"), ("reunion", "Reunión")],
        validators=[DataRequired()],
    )
    responsible_member_id = SelectField("Responsable", coerce=int, choices=[(0, "---")], validators=[Optional()])
    status = StringField("Estado", validators=[Optional(), Length(max=30)])
    attendance = IntegerField("Asistencia aproximada", validators=[Optional(), NumberRange(min=0)])
    submit = SubmitField("Guardar")


class MinistryForm(FlaskForm):
    name = StringField("Nombre", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Descripción", validators=[Optional(), Length(max=2000)])
    submit = SubmitField("Guardar")


class MinistryAssignmentForm(FlaskForm):
    member_id = SelectField("Miembro", coerce=int, validators=[DataRequired()])
    ministry_id = SelectField("Ministerio", coerce=int, validators=[DataRequired()])
    role_in_ministry = StringField("Rol en ministerio", validators=[Optional(), Length(max=120)])
    start_date = DateField("Fecha inicio", validators=[Optional()])
    end_date = DateField("Fecha fin", validators=[Optional()])
    active = BooleanField("Activo", default=True)
    submit = SubmitField("Guardar")


class SettingsForm(FlaskForm):
    name = StringField("Nombre de la iglesia", validators=[DataRequired(), Length(max=150)])
    code = StringField("Código de iglesia", validators=[DataRequired(), Length(max=50)])
    timezone = StringField("Zona horaria", validators=[Optional(), Length(max=64)])
    primary_color = StringField("Color primario", validators=[Optional(), Length(max=20)])
    submit = SubmitField("Guardar")


class UserForm(FlaskForm):
    """Formulario genérico para gestión de usuarios dentro de una iglesia."""

    name = StringField("Nombre", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    role = SelectField(
        "Rol",
        choices=[
            ("admin", "Administrador"),
            ("editor", "Editor"),
            ("viewer", "Lector"),
        ],
        validators=[DataRequired()],
    )
    password = PasswordField("Contraseña (dejar en blanco para no cambiar)", validators=[Optional(), Length(min=6)])
    submit = SubmitField("Guardar")


class TenantAdminForm(FlaskForm):
    """Formulario específico para crear el admin inicial de una iglesia."""

    name = StringField("Nombre", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField("Contraseña", validators=[DataRequired(), Length(min=6, max=128)])
    submit = SubmitField("Crear administrador")

