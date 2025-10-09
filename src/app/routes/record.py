"""
============================================================
    Archivo: record.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Definición de rutas para la gestión de registros.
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
from app.schemas.record import RecordSchema
from app.services import record as record_service
from app.utils.schema import schema_to_model

from marshmallow import ValidationError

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
    "record",
    description="CRUD para la gestion de registros",
    path="/records"
)

record_model = schema_to_model(api, RecordSchema())


@api.route("")
class recordList(Resource):
    @jwt_required(role="admin")
    @api.expect(record_model)
    @api.response(201, "Procedimiento creado correctamente")
    @api.response(400, "Error de validación")
    def post(self):
        """Crear un nuevo procedimiento"""
        json_data = request.get_json()
        try:
            data = RecordSchema().load(json_data)
            record = record_service.create_record(data)
            return RecordSchema().dump(record), 201
        except ValidationError as err:
            logger.warning(f"Error de validación: {err.messages}")
            return {"errors": err.messages}, 400
        except ValueError as err:
            logger.error(f"Error al crear procedimiento: {err}")
            return {"error": str(err)}, 400

    @api.response(200, "Lista de registros")
    def get(self):
        """Listar registros con filtros y paginación"""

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

        result = record_service.list_records(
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


@api.route("/<int:record_id>")
@api.param("record_id", "ID del Procedimiento")
class recordDetail(Resource):
    @api.response(200, "Procedimiento obtenido correctamente")
    @api.response(404, "Procedimiento no encontrado")
    def get(self, record_id):
        """Obtener un Procedimiento por ID"""
        try:
            logger.info(f"Get record id={record_id}")
            record = record_service.get_record(record_id)
            logger.info(record)
            return RecordSchema().dump(record)
        except ValueError as err:
            logger.warning(f"Procedimiento no encontrado: {record_id}")
            return {"error": str(err)}, 404

    @jwt_required(role="admin")
    @api.expect(record_model)
    @api.response(200, "Procedimiento actualizado correctamente")
    @api.response(400, "Error de validación")
    def put(self, record_id):
        """Actualizar datos de un Procedimiento"""
        json_data = request.get_json()
        try:
            data = RecordSchema().load(json_data, partial=True)
            record = record_service.update_record(
                record_id, data, current_user=get_jwt_identity()
            )
            return RecordSchema().dump(record)
        except ValidationError as err:
            return {"errors": err.messages}, 400
        except ValueError as err:
            return {"error": str(err)}, 400

    @jwt_required(role="admin")
    @api.response(200, "Procedimiento eliminado correctamente")
    @api.response(404, "Procedimiento no encontrado")
    def delete(self, record_id):
        """Eliminar un Procedimiento"""
        try:
            record_service.delete_record(
                record_id, current_user=get_jwt_identity()
            )
            return {"message": "Procedimiento eliminado"}, 200
        except ValueError as err:
            return {"error": str(err)}, 404
