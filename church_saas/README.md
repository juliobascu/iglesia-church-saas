# church_saas

Aplicación SaaS multi-iglesia (multi-tenant) construida con **Flask + SQLite + SQLAlchemy + Alembic**, frontend con **HTML + CSS + JavaScript vanilla** y autenticación con **Flask-Login** usando sesiones seguras.

## Características principales

- Multi-iglesia (multi-tenant) con aislamiento lógico por `church_id`.
- Roles: **superadmin**, **admin**, **editor**, **viewer**.
- Módulos:
  - Miembros
  - Diezmos y ofrendas
  - Actividades y cultos
  - Ministerios y asignaciones
  - Reportes
  - Configuración por iglesia
  - Gestión de usuarios (solo para admins / superadmin)
- Autenticación con sesiones, CSRF, hash de contraseñas, rate limiting básico y cabeceras de seguridad.

## Estructura del proyecto

```text
church_saas/
  app/
    __init__.py
    config.py
    extensions.py
    models.py
    security.py
    auth/
    tenants/
    members/
    finance/
    events/
    ministries/
    reports/
    settings/
    users/
    templates/
    static/
  migrations/
  tests/
  wsgi.py
  requirements.txt
  README.md
```

## Configuración local

### 1. Crear entorno virtual e instalar dependencias

```bash
cd church_saas
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```bash
FLASK_ENV=development
SECRET_KEY=una-clave-segura-larga
DATABASE_URL=sqlite:///instance/church_saas.db
SECURE_COOKIE=False
```

En producción (PythonAnywhere) debes poner estas variables en el panel de configuración de la web app y usar `SECURE_COOKIE=True`.

### 3. Inicializar la base de datos

```bash
flask db init      # solo la primera vez si no existe migrations/
flask db migrate -m "initial schema"
flask db upgrade
```

### 4. Crear superadmin

```bash
flask create-superadmin
```

Se te pedirá:
- Email
- Nombre
- Password

### 5. Ejecutar la aplicación en local

```bash
flask run
```

Abrir en el navegador: `http://127.0.0.1:5000`

---

## Despliegue en PythonAnywhere

### 1. Subir el código

- Sube el contenido de `church_saas` a tu cuenta de PythonAnywhere (por ejemplo a `/home/tu_usuario/church_saas`).

### 2. Crear e instalar entorno virtual

En la consola de PythonAnywhere:

```bash
cd /home/tu_usuario/church_saas
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configurar la web app

En el panel de PythonAnywhere:

- Crear una nueva **Web app** con **Flask** y **Python 3.11**.
- Apuntar el **Working directory** a: `/home/tu_usuario/church_saas`
- Apuntar el **WSGI file** a `wsgi.py` dentro del proyecto:  
  Por ejemplo: `/home/tu_usuario/church_saas/wsgi.py`
- Configurar el **virtualenv** a: `/home/tu_usuario/church_saas/venv`

### 4. Variables de entorno en PythonAnywhere

En la configuración de la web app → **Environment variables**:

```text
FLASK_ENV=production
SECRET_KEY=una-clave-muy-segura-y-larga
DATABASE_URL=sqlite:////home/tu_usuario/church_saas/instance/church_saas.db
SECURE_COOKIE=True
```

> Nota: para SQLite en PythonAnywhere usamos **4 barras** después de `sqlite:` porque es una ruta absoluta.

### 5. Migraciones en producción

En una consola Bash de PythonAnywhere:

```bash
cd /home/tu_usuario/church_saas
source venv/bin/activate
flask db upgrade
flask create-superadmin
```

### 6. Recargar la web app

En el panel de PythonAnywhere pulsa **Reload** para aplicar los cambios.

---

## Tests

Para ejecutar los tests básicos:

```bash
pytest
```

Incluye pruebas para:
- Login
- Aislamiento multi-tenant
- CRUD de miembros.

