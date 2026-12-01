"""Crea las tablas y una iglesia de demostración (para el despliegue en Render).

Uso:  python seed_demo.py
Cuenta demo: admin@demo.cl / demo1234  (solo datos de ejemplo)
"""
import os

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Church, RoleEnum, User

os.makedirs(os.path.join(os.path.dirname(__file__), "instance"), exist_ok=True)

app = create_app()
with app.app_context():
    db.create_all()
    if not Church.query.filter_by(code="demo").first():
        church = Church(name="Iglesia Demo", code="demo", primary_color="#1e293b", timezone="UTC")
        db.session.add(church)
        db.session.flush()
        db.session.add(
            User(
                email="admin@demo.cl",
                name="Administrador Demo",
                password_hash=generate_password_hash("demo1234"),
                role=RoleEnum.ADMIN,
                church_id=church.id,
                is_active=True,
            )
        )
        db.session.commit()
    print("Base de datos demo lista")
