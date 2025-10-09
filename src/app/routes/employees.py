"""
============================================================
    Archivo: employees.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Definición de rutas para la gestión de empleados.
    Autor: aceron
    Fecha de creación: Octubre, 2025
    Última modificación: Octubre, 2025
============================================================
"""
import logging
from flask import request, current_app
from flask_restx import Namespace, Resource
from flask_jwt_extended import get_jwt_identity
from marshmallow import ValidationError

from app.auth import jwt_required
from app.schemas.employee import EmployeeSchema
from app.utils.schema import schema_to_model
from app.services import employee as employee_service


# ============================================================
# Configuración del logger
# ============================================================
logger = logging.getLogger(__name__)

logger.setLevel(getattr(logging, current_app.config.get(
    'LOG_LEVEL', 'DEBUG').upper(), logging.INFO))

if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(name)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)


# ============================================================
# Namespace y schemas
# ============================================================
api = Namespace(
    "employees",
    description="CRUD para la gestión de empleados",
    path="/employees"
)

employee_model = schema_to_model(api, EmployeeSchema())  # Para Swagger

# ============================================================
# Rutas
# ============================================================


@api.route("")
class EmployeeList(Resource):
    @jwt_required(role="admin")
    @api.expect(employee_model)
    @api.response(201, "Empleado creado correctamente")
    @api.response(400, "Error de validación")
    def post(self):
        """Crear un nuevo empleado"""
        json_data = request.get_json()
        try:
            data = EmployeeSchema().load(json_data)
            employee = employee_service.create_employee(
                data, current_user=get_jwt_identity()
            )
            return EmployeeSchema().dump(employee), 201
        except ValidationError as err:
            logger.warning(f"Error de validación: {err.messages}")
            return {"errors": err.messages}, 400
        except ValueError as err:
            logger.error(f"Error al crear empleado: {err}")
            return {"error": str(err)}, 400

    @api.response(200, "Lista de empleados")
    def get(self):
        """Listar empleados con filtros y paginación"""

        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 10))
        sort_by = request.args.get("sort_by", "id")
        order = request.args.get("order", "asc")
        q = request.args.get("q", None)
        role = request.args.get("role", None)

        filters = {}
        if q:
            filters["q"] = q
        if role:
            filters["role"] = role

        result = employee_service.list_employees(
            filters=filters,
            page=page,
            per_page=per_page,
            sort_by=sort_by,
            order=order
        )

        return {
            "total": result["total"],
            "page": result["page"],
            "per_page": result["per_page"],
            "pages": result["pages"],
            "items": result["items"]
        }, 200


@api.route("/<int:employee_id>")
@api.param("employee_id", "ID del empleado")
class EmployeeDetail(Resource):
    @api.response(200, "Empleado obtenido correctamente")
    @api.response(404, "Empleado no encontrado")
    def get(self, employee_id):
        """Obtener un empleado por ID"""
        try:
            logger.info(f"Get employee id={employee_id}")
            employee = employee_service.get_employee(employee_id)
            logger.info(employee)
            return EmployeeSchema().dump(employee)
        except ValueError as err:
            logger.warning(f"Empleado no encontrado: {employee_id}")
            return {"error": str(err)}, 404

    @jwt_required(role="admin")
    @api.expect(employee_model)
    @api.response(200, "Empleado actualizado correctamente")
    @api.response(400, "Error de validación")
    def put(self, employee_id):
        """Actualizar datos de un empleado"""
        json_data = request.get_json()
        try:
            data = EmployeeSchema().load(json_data, partial=True)
            employee = employee_service.update_employee(
                employee_id, data, current_user=get_jwt_identity()
            )
            return EmployeeSchema().dump(employee)
        except ValidationError as err:
            return {"errors": err.messages}, 400
        except ValueError as err:
            return {"error": str(err)}, 400

    @jwt_required(role="admin")
    @api.response(200, "Empleado eliminado correctamente")
    @api.response(404, "Empleado no encontrado")
    def delete(self, employee_id):
        """Eliminar un empleado"""
        try:
            employee_service.delete_employee(
                employee_id, current_user=get_jwt_identity()
            )
            return {"message": "Empleado eliminado"}, 200
        except ValueError as err:
            return {"error": str(err)}, 404
