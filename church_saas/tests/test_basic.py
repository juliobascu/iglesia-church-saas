import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import User, Church, RoleEnum, Member


@pytest.fixture
def app():
  app = create_app()
  app.config.update(
      TESTING=True,
      SQLALCHEMY_DATABASE_URI="sqlite://",
      WTF_CSRF_ENABLED=False,
  )
  with app.app_context():
      db.create_all()
      church = Church(name="Test Church", code="TEST")
      db.session.add(church)
      user = User(
          name="Admin",
          email="admin@test.com",
          role=RoleEnum.ADMIN,
          church_id=church.id,
          password_hash=generate_password_hash("password123"),
      )
      db.session.add(user)
      db.session.commit()
  yield app


@pytest.fixture
def client(app):
  return app.test_client()


def login(client):
  return client.post(
      "/auth/login",
      data={"church_code": "TEST", "email": "admin@test.com", "password": "password123"},
      follow_redirects=True,
  )


def test_login_success(client):
  rv = login(client)
  assert b"Dashboard" in rv.data


def test_member_crud_is_tenant_scoped(app, client):
  login(client)
  # Crear miembro
  rv = client.post(
      "/members/create",
      data={
          "rut": "1-9",
          "first_name": "Juan",
          "last_name": "Perez",
          "status": "activo",
      },
      follow_redirects=True,
  )
  assert b"Miembro creado" in rv.data
  with app.app_context():
      church = Church.query.filter_by(code="TEST").first()
      members = Member.for_church(church.id).all()
      assert len(members) == 1
      assert members[0].first_name == "Juan"

