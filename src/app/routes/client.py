"""
============================================================
    Archivo: client.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Definición de rutas para la gestión de clientes.
                 Documentación ampliada de Swagger y logging detallado.
    Autor: aceron
    Fecha de creación: Octubre, 2025
    Última modificación: Octubre, 2025
============================================================
"""
import logging

from flask import request, current_app
from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import get_jwt_identity
from marshmallow import ValidationError
from flask_jwt_extended.exceptions import JWTExtendedException

from app.auth import jwt_required
from app.schemas.client import clientchema
from app.utils.schema import schema_to_model
from app.services import client as client_service

# -----------------------------
# Logger
# -----------------------------
logger = logging.getLogger(__name__)
logger.setLevel(getattr(logging, current_app.config.get(
    'LOG_LEVEL', 'DEBUG').upper(), logging.INFO))
if not logger.handlers:
    for handler in logger.handlers:
        logger.addHandler(handler)

# -----------------------------
# Namespace y schemas
# -----------------------------
api = Namespace(
    "clients",
    description="CRUD para la gestión de clientes",
    path="/clients"
)
client_schema = clientchema()
client_model = schema_to_model(api, client_schema)

# -----------------------------
# Manejo global de errores
# -----------------------------


@api.errorhandler(ValueError)
def handle_value_error(error):
    logger.error(f"ValueError: {error}")
    return {"error": str(error)}, 400


@api.errorhandler(ValidationError)
def handle_validation_error(error):
    logger.error(f"ValidationError: {error.messages}")
    return {"errors": error.messages}, 400


@api.errorhandler(JWTExtendedException)
def handle_jwt_error(error):
    logger.warning(f"JWT error: {str(error)}")
    return {"error": "JWT error", "msg": str(error)}, 401


@api.errorhandler(Exception)
def handle_unexpected_error(error):
    logger.exception("Unexpected error")
    return {"error": "Internal server error", "msg": str(error)}, 500

# -----------------------------
# Rutas de clientes
# -----------------------------


@api.route("")
class ClientList(Resource):
    @api.doc(
        "Listar clientes",
        params={
            "page": "Número de página para paginación (default=1)",
            "per_page": "Número de clientes por página (default=10)",
            "sort_by": "Campo para ordenar (default='id')",
            "order": "Orden de listado: 'asc' o 'desc' (default='asc')",
            "q": "Texto para filtrar clientes por nombre o email"
        },
        responses={
            200: "Lista de clientes",
            400: "Error en los parámetros de consulta",
            401: "No autorizado"
        }
    )
    @jwt_required(role="admin")
    def get(self):
        """Obtiene una lista paginada de clientes con filtros y ordenamiento"""
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 10))
        sort_by = request.args.get("sort_by", "id")
        order = request.args.get("order", "asc")
        q = request.args.get("q", None)

        filters = {"q": q} if q else {}
        logger.info(
            f"[GET] List clients: page={page}, per_page={per_page}, "
            f"sort_by={sort_by}, order={order}, filters={filters}"
        )

        result = client_service.list_client(
            filters=filters, page=page, per_page=per_page, sort_by=sort_by, order=order
        )

        logger.debug(f"Serialized clients: {result['items']}")

        return {
            "total": result["total"],
            "page": result["page"],
            "per_page": result["per_page"],
            "pages": result["pages"],
            "items": result["items"]
        }

    @api.doc(
        "Crear cliente",
        responses={
            201: "Cliente creado correctamente",
            400: "Error de validación",
            401: "No autorizado"
        }
    )
    @api.expect(client_model, validate=True)
    @jwt_required(role="admin")
    def post(self):
        """Crea un nuevo cliente"""
        json_data = request.get_json()
        logger.debug(f"[POST] Creating client with data: {json_data}")

        data = client_schema.load(json_data)
        current_user = get_jwt_identity()
        logger.debug(f"Current user: {current_user}")

        client = client_service.create_client(data)
        client_dict = client_schema.dump(client)
        logger.info(
            f"Client created: id={client_dict['id']} by user={current_user}")

        return client_dict, 201


@api.route("/<int:client_id>")
class ClientDetail(Resource):
    @api.doc(
        "Obtener cliente",
        responses={
            200: "Cliente encontrado",
            401: "No autorizado",
            404: "Cliente no encontrado"
        }
    )
    @jwt_required(role="admin")
    def get(self, client_id):
        """Obtiene un cliente por su ID"""
        logger.info(f"[GET] Get client id={client_id}")
        client = client_service.get_client(client_id)
        result = client_schema.dump(client)
        logger.debug(f"Client data: {result}")
        return result

    @api.doc(
        "Actualizar cliente",
        responses={
            200: "Cliente actualizado correctamente",
            400: "Error de validación",
            401: "No autorizado",
            404: "Cliente no encontrado"
        }
    )
    @api.expect(client_model, validate=True)
    @jwt_required(role="admin")
    def put(self, client_id):
        """Actualiza los datos de un cliente existente"""
        json_data = request.get_json()
        logger.info(
            f"[PUT] Updating client id={client_id} with data: {json_data}")

        data = client_schema.load(json_data, partial=True)
        current_user = get_jwt_identity()
        client = client_service.update_client(
            client_id, data, current_user=current_user)
        logger.info(f"Client updated: id={client.id} by user={current_user}")

        return client_schema.dump(client)

    @api.doc(
        "Eliminar cliente",
        responses={
            200: "Cliente eliminado correctamente",
            401: "No autorizado",
            404: "Cliente no encontrado"
        }
    )
    @jwt_required(role="admin")
    def delete(self, client_id):
        """Elimina un cliente por su ID"""
        logger.info(f"[DELETE] Deleting client id={client_id}")
        current_user = get_jwt_identity()
        client_service.delete_client(client_id, current_user=current_user)
        logger.info(f"Client deleted: id={client_id} by user={current_user}")

        return {"message": "Client deleted"}, 200
