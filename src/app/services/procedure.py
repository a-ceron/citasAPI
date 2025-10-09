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

from sqlalchemy.exc import IntegrityError
from app.db import session_scope
from app.models.procedure import Procedure

from sqlalchemy.exc import IntegrityError
from app.db import session_scope
from app.models.procedure import Procedure
from app.schemas.procedure import ProcedureSchema


# -----------------------------
# Configuración de logging
# -----------------------------
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
handler = logging.StreamHandler()
formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)
handler.setFormatter(formatter)
logger.addHandler(handler)


def create_procedure(data):
    """Create a new procedure with validation."""
    if data.get("suggested_cost", 0) <= 0:
        raise ValueError("suggested_cost must be positive.")
    if data.get("duration_minutes", 0) <= 0:
        raise ValueError("duration_minutes must be positive.")

    with session_scope() as session:
        proc = Procedure(**data)
        session.add(proc)
        try:
            session.commit()
            session.refresh(proc)
        except IntegrityError:
            session.rollback()
            raise ValueError(
                f"Procedure with name '{data.get('name')}' already exists.")
        return proc


def list_procedures(page=1, per_page=10, filters=None, sort_by="id", order="asc"):
    """List procedures with optional filters, pagination, and sorting."""
    filters = filters or {}

    with session_scope() as session:
        query = session.query(Procedure)

        # Filtering
        if "name" in filters:
            query = query.filter(Procedure.name.ilike(f"%{filters['name']}%"))

        # Sorting
        if hasattr(Procedure, sort_by):
            col = getattr(Procedure, sort_by)
            query = query.order_by(col.asc() if order == "asc" else col.desc())

        total = query.count()
        pages = (total + per_page - 1) // per_page

        # Pagination
        items = query.offset((page - 1) * per_page).limit(per_page).all()

        procedure_schema = ProcedureSchema(many=True)
        items_dict = procedure_schema.dump(items)
        logger.debug(f"Serialized client data: {items_dict}")

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": pages,
            "items": items_dict  # Marshmallow will handle serialization
        }


def get_procedure(proc_id):
    with session_scope() as session:
        proc = session.get(Procedure, proc_id)
        if not proc:
            raise ValueError(f"Procedure with id {proc_id} not found.")
        # Serialize while session is active
        return ProcedureSchema().dump(proc)


def update_procedure(proc_id, data):
    """Update a procedure with validation."""
    with session_scope() as session:
        proc = session.get(Procedure, proc_id)
        if not proc:
            raise ValueError(f"Procedure with id {proc_id} not found.")

        if "suggested_cost" in data and data["suggested_cost"] <= 0:
            raise ValueError("suggested_cost must be positive.")
        if "duration_minutes" in data and data["duration_minutes"] <= 0:
            raise ValueError("duration_minutes must be positive.")

        for key, value in data.items():
            setattr(proc, key, value)

        try:
            session.commit()
            session.refresh(proc)
        except IntegrityError:
            session.rollback()
            raise ValueError(
                f"Procedure with name '{data.get('name')}' already exists.")
        return proc


def delete_procedure(proc_id):
    """Delete a procedure by ID."""
    with session_scope() as session:
        proc = session.get(Procedure, proc_id)
        if not proc:
            raise ValueError(f"Procedure with id {proc_id} not found.")
        session.delete(proc)
        session.commit()
        return proc
