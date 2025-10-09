import click
from flask_jwt_extended import create_access_token
from app.db import db
from app.models.employee import Employee
from app.schemas.employee import EmployeeSchema
from datetime import date


def register_cli_commands(app):

    @app.cli.command("create-superuser")
    @click.argument("email")
    @click.argument("password")
    @click.option("--first-name", default="Admin")
    @click.option("--last-name", default="User")
    @click.option("--phone", default="+1234567890")
    @click.option("--hired-date", default=str(date.today()))
    def create_superuser(email, password, first_name, last_name, phone, hired_date):
        """
        Crea un superusuario (role='admin') si no existe y devuelve un JWT.
        """
        schema = EmployeeSchema()

        # Verificar si ya existe un admin
        admin_user = db.session.query(Employee).filter(
            Employee.role == "admin").first()
        if admin_user:
            click.echo(f"Superusuario ya existe: {admin_user.email}")
            token = create_access_token(
                identity={"id": admin_user.id,
                          "email": admin_user.email, "role": admin_user.role}
            )
            click.echo(f"JWT: {token}")
            return

        # Preparar payload
        payload = {
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
            "role": "admin",
            "hired_date": hired_date,
            "is_active": True
        }

        # Validar datos con Marshmallow
        try:
            validated_data = schema.load(payload)
        except Exception as e:
            click.echo(f"Error de validación: {e}")
            return

        # Crear superusuario
        new_admin = Employee(**validated_data)
        new_admin.set_password(password)  # método que hash la contraseña
        db.session.add(new_admin)
        db.session.commit()

        click.echo(f"Superusuario creado: {email}")
        with app.app_context():
            token = create_access_token(
                identity=new_admin.id, additional_claims={"role": "admin"})
        click.echo(f"JWT: {token}")
