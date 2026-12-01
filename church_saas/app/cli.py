import click
from werkzeug.security import generate_password_hash
from flask.cli import with_appcontext

from .extensions import db
from .models import User, Church, RoleEnum


def register_commands(app):
    @app.cli.command("create-superadmin")
    @click.option("--email", prompt="Email del superadmin")
    @click.option("--name", prompt="Nombre del superadmin")
    @click.option("--password", prompt="Contraseña", hide_input=True, confirmation_prompt=True)
    @with_appcontext
    def create_superadmin(email, name, password):
        """Crear un usuario superadmin."""
        existing = User.query.filter_by(email=email.lower().strip()).first()
        if existing:
            click.echo(f"Error: Ya existe un usuario con el email {email}")
            return

        user = User(
            email=email.lower().strip(),
            name=name,
            password_hash=generate_password_hash(password),
            role=RoleEnum.SUPERADMIN,
            church_id=None,  # Superadmin no pertenece a una iglesia específica
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()
        click.echo(f"Superadmin '{name}' creado exitosamente con email {email}")

    @app.cli.command("create-tenant")
    @click.option("--church-name", prompt="Nombre de la iglesia")
    @click.option("--church-code", prompt="Código único de la iglesia")
    @click.option("--admin-email", prompt="Email del administrador")
    @click.option("--admin-name", prompt="Nombre del administrador")
    @click.option("--admin-password", prompt="Contraseña del administrador", hide_input=True, confirmation_prompt=True)
    @with_appcontext
    def create_tenant(church_name, church_code, admin_email, admin_name, admin_password):
        """Crear una nueva iglesia (tenant) con su administrador."""
        existing_church = Church.query.filter_by(code=church_code.strip()).first()
        if existing_church:
            click.echo(f"Error: Ya existe una iglesia con el código '{church_code}'")
            return

        existing_user = User.query.filter_by(email=admin_email.lower().strip()).first()
        if existing_user:
            click.echo(f"Error: Ya existe un usuario con el email {admin_email}")
            return

        church = Church(
            name=church_name,
            code=church_code.strip(),
            primary_color="#1e293b",
            timezone="UTC",
        )
        db.session.add(church)
        db.session.flush()

        admin = User(
            email=admin_email.lower().strip(),
            name=admin_name,
            password_hash=generate_password_hash(admin_password),
            role=RoleEnum.ADMIN,
            church_id=church.id,
            is_active=True,
        )
        db.session.add(admin)
        db.session.commit()
        click.echo(
            f"Iglesia '{church_name}' (código: {church_code}) creada exitosamente con administrador '{admin_name}'"
        )

    @app.cli.command("reset-password")
    @click.option("--email", prompt="Email del usuario")
    @click.option("--new-password", prompt="Nueva contraseña", hide_input=True, confirmation_prompt=True)
    @with_appcontext
    def reset_password(email, new_password):
        """Resetear la contraseña de un usuario."""
        user = User.query.filter_by(email=email.lower().strip()).first()
        if not user:
            click.echo(f"Error: No se encontró un usuario con el email {email}")
            return

        user.password_hash = generate_password_hash(new_password)
        db.session.commit()
        click.echo(f"Contraseña actualizada para el usuario {email}")
