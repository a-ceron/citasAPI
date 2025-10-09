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
from sqlalchemy import select, asc, desc
from datetime import datetime

from app.db import session_scope
from app.models.employee import Employee
from app.schemas.employee import EmployeeSchema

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


def list_employees(filters=None, page=1, per_page=10, sort_by="id", order="asc"):
    """Lista empleados con filtros, paginación y orden."""
    filters = filters or {}
    with session_scope() as session:
        query = session.query(Employee).filter(Employee.is_deleted == False)

        # ---- Filtros ----
        q = filters.get("q")
        if q:
            q_filter = f"%{q}%"
            query = query.filter(
                (Employee.first_name.ilike(q_filter)) |
                (Employee.last_name.ilike(q_filter)) |
                (Employee.email.ilike(q_filter))
            )

        if "role" in filters:
            query = query.filter(Employee.role == filters["role"])

        # ---- Paginación ----
        total = query.count()
        pages = (total + per_page - 1) // per_page
        logger.info(
            f"Total clients after filtering: {total}, total pages: {pages}")
        # ---- Orden ----
        sort_column = getattr(Employee, sort_by, Employee.id)
        sort_column = desc(sort_column) if order.lower(
        ) == "desc" else asc(sort_column)

        items = query.order_by(sort_column).offset(
            (page - 1) * per_page).limit(per_page).all()

        # ---- Serialización antes de cerrar sesión ----
        employe_schema = EmployeeSchema(many=True)
        items_dict = employe_schema.dump(items)
        logger.debug(f"Serialized client data: {items_dict}")

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": pages,
            "items": items_dict,
        }


def delete_employee(employee_id):
    """Soft-delete de un empleado."""
    with session_scope() as session:
        employee = session.get(Employee, employee_id)
        if not employee or employee.is_deleted:
            logging.warning(f"Employee not found: id={employee_id}")
            raise ValueError(f"Employee with id {employee_id} not found.")
        employee.is_deleted = True
        employee.deleted_at = datetime.utcnow()

        session.commit()
        return EmployeeSchema().dump(employee)


def create_employee(data):
    """Crea un nuevo empleado, validando duplicados de email."""
    with session_scope() as session:
        existing = session.scalar(select(Employee).where(
            Employee.email == data.get("email")))
        if existing:
            logger.warning(
                f"Attempted to create duplicate email: {data.get('email')}")
            raise ValueError(f"Email '{data.get('email')}' already exists.")

        employee = Employee(**data)
        session.add(employee)
        try:
            session.commit()
            session.refresh(employee)
        except IntegrityError:
            session.rollback()
            raise ValueError("Email already exists.")

        return EmployeeSchema().dump(employee)


def get_employee(employee_id):
    """Devuelve un empleado por ID o raise ValueError si no existe."""
    with session_scope() as session:
        employee = session.get(Employee, employee_id)
        if not employee or employee.is_deleted:
            logger.warning(f"Employee not found id={employee_id}")
            raise ValueError(f"Employee with id {employee_id} not found.")
        logger.info(f"Retrieved employee: id={employee_id}")
        return EmployeeSchema().dump(employee)


def update_employee(employee_id, data):
    """Actualiza un empleado existente."""
    with session_scope() as session:
        employee = session.get(Employee, employee_id)
        if not employee or employee.is_deleted:
            raise ValueError(f"Employee with id {employee_id} not found.")

        for key, value in data.items():
            setattr(employee, key, value)

        try:
            session.commit()
            session.refresh(employee)
        except IntegrityError:
            session.rollback()
            raise ValueError("Email already exists.")

        return EmployeeSchema().dump(employee)
