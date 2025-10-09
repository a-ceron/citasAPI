from sqlalchemy.exc import IntegrityError
from app.db import session_scope
from app.models.record import Record
from app.models.client import Client
from app.models.employee import Employee
from app.models.procedure import Procedure
from app.schemas.record import RecordSchema


def create_record(data):
    """Create a new record with validation and proper serialization."""
    if data.get("cost", 0) <= 0:
        raise ValueError("cost must be positive.")

    with session_scope() as session:
        # Check foreign keys
        if not session.get(Client, data["client_id"]):
            raise ValueError(f"Client id {data['client_id']} does not exist.")
        if not session.get(Employee, data["employee_id"]):
            raise ValueError(
                f"Employee id {data['employee_id']} does not exist.")
        if not session.get(Procedure, data["procedure_id"]):
            raise ValueError(
                f"Procedure id {data['procedure_id']} does not exist.")

        record = Record(**data)
        session.add(record)
        try:
            session.commit()
            session.refresh(record)  # Refresh while session is active
        except IntegrityError:
            session.rollback()
            raise ValueError(
                "Failed to create record due to database constraint.")

        # Serialize while session is active
        return RecordSchema().dump(record)


def list_records(page=1, per_page=10, filters=None, sort_by="id", order="asc"):
    """List records with optional filters, pagination, and sorting."""
    filters = filters or {}

    with session_scope() as session:
        query = session.query(Record)

        # Filtering
        if "client_id" in filters:
            query = query.filter(Record.client_id == filters["client_id"])
        if "employee_id" in filters:
            query = query.filter(Record.employee_id == filters["employee_id"])
        if "procedure_id" in filters:
            query = query.filter(Record.procedure_id ==
                                 filters["procedure_id"])

        # Sorting
        if hasattr(Record, sort_by):
            col = getattr(Record, sort_by)
            query = query.order_by(col.asc() if order == "asc" else col.desc())

        total = query.count()
        pages = (total + per_page - 1) // per_page

        # Pagination
        items = query.offset((page - 1) * per_page).limit(per_page).all()

        # Serialize while session is active
        items_serialized = RecordSchema(many=True).dump(items)

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": pages,
            "items": items_serialized
        }


def get_record(record_id):
    """Retrieve a single record by ID with serialization."""
    with session_scope() as session:
        record = session.get(Record, record_id)
        if not record:
            raise ValueError(f"Record with id {record_id} not found.")
        return RecordSchema().dump(record)


def update_record(record_id, data):
    """Update a record with validation and serialization."""
    with session_scope() as session:
        record = session.get(Record, record_id)
        if not record:
            raise ValueError(f"Record with id {record_id} not found.")
        if "cost" in data and data["cost"] <= 0:
            raise ValueError("cost must be positive.")

        for key, value in data.items():
            setattr(record, key, value)

        try:
            session.commit()
            session.refresh(record)
        except IntegrityError:
            session.rollback()
            raise ValueError(
                "Failed to update record due to database constraint.")

        return RecordSchema().dump(record)


def delete_record(record_id):
    """Delete a record by ID and return serialized object."""
    with session_scope() as session:
        record = session.get(Record, record_id)
        if not record:
            raise ValueError(f"Record with id {record_id} not found.")
        session.delete(record)
        session.commit()

        return RecordSchema().dump(record)
