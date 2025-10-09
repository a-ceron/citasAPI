"""
============================================================
    Archivo: procedure.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Definición de rutas para la gestión de procedimientos.
    Autor: aceron
    Fecha de creación: Octubre, 2025
    Última modificación: Octubre, 2025
============================================================
"""

import logging
from flask import request
from flask_restx import Namespace, Resource
from flask_jwt_extended import get_jwt_identity
from marshmallow import ValidationError

from app.auth import jwt_required
from app.utils.schema import schema_to_model
from app.schemas.procedure import ProcedureSchema
from app.services import procedure as procedure_service


# ============================================================
# Configuración del logger
# ============================================================
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(name)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)


api = Namespace(
    "procedure",
    description="CRUD para la gestion de procedimientos",
    path="/procedures"
)

procedure_model = schema_to_model(api, ProcedureSchema())

# ============================================================
# Rutas
# ============================================================


@api.route("")
class ProcedureList(Resource):
    @jwt_required(role="admin")
    @api.expect(procedure_model)
    @api.response(201, "Procedimiento creado correctamente")
    @api.response(400, "Error de validación")
    def post(self):
        """Crear un nuevo procedimiento"""
        json_data = request.get_json()
        try:
            data = ProcedureSchema().load(json_data)
            procedure = procedure_service.create_procedure(data)
            return ProcedureSchema().dump(procedure), 201
        except ValidationError as err:
            logger.warning(f"Error de validación: {err.messages}")
            return {"errors": err.messages}, 400
        except ValueError as err:
            logger.error(f"Error al crear procedimiento: {err}")
            return {"error": str(err)}, 400

    @api.response(200, "Lista de Procedimientos")
    def get(self):
        """Listar Procedimientos con filtros y paginación"""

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

        result = procedure_service.list_procedures(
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


@api.route("/<int:procedure_id>")
@api.param("procedure_id", "ID del Procedimiento")
class procedureDetail(Resource):
    @api.response(200, "Procedimiento obtenido correctamente")
    @api.response(404, "Procedimiento no encontrado")
    def get(self, procedure_id):
        """Obtener un Procedimiento por ID"""
        try:
            logger.info(f"Get procedure id={procedure_id}")
            procedure = procedure_service.get_procedure(procedure_id)
            logger.info(procedure)
            return ProcedureSchema().dump(procedure)
        except ValueError as err:
            logger.warning(f"Procedimiento no encontrado: {procedure_id}")
            return {"error": str(err)}, 404

    @jwt_required(role="admin")
    @api.expect(procedure_model)
    @api.response(200, "Procedimiento actualizado correctamente")
    @api.response(400, "Error de validación")
    def put(self, procedure_id):
        """Actualizar datos de un Procedimiento"""
        json_data = request.get_json()
        try:
            data = ProcedureSchema().load(json_data, partial=True)
            procedure = procedure_service.update_procedure(
                procedure_id, data, current_user=get_jwt_identity()
            )
            return ProcedureSchema().dump(procedure)
        except ValidationError as err:
            return {"errors": err.messages}, 400
        except ValueError as err:
            return {"error": str(err)}, 400

    @jwt_required(role="admin")
    @api.response(200, "Procedimiento eliminado correctamente")
    @api.response(404, "Procedimiento no encontrado")
    def delete(self, procedure_id):
        """Eliminar un Procedimiento"""
        try:
            procedure_service.delete_procedure(
                procedure_id, current_user=get_jwt_identity()
            )
            return {"message": "Procedimiento eliminado"}, 200
        except ValueError as err:
            return {"error": str(err)}, 404
