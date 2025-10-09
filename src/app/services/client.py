"""
============================================================
    Archivo: client.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Servicios para la gestión de clientes con logs.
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
from app.models.client import Client
from app.schemas.client import clientchema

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


def list_client(filters=None, page=1, per_page=10, sort_by="id", order="asc"):
    filters = filters or {}
    with session_scope() as session:
        logger.info(
            f"Listing clients: page={page}, per_page={per_page}, sort_by={sort_by}, order={order}, filters={filters}")

        query = session.query(Client).filter(Client.is_deleted == False)

        q = filters.get("q")
        if q:
            q_filter = f"%{q}%"
            query = query.filter(
                (Client.first_name.ilike(q_filter)) |
                (Client.last_name.ilike(q_filter)) |
                (Client.email.ilike(q_filter))
            )
            logger.debug(f"Applied search filter: {q_filter}")

        total = query.count()
        pages = (total + per_page - 1) // per_page
        logger.info(
            f"Total clients after filtering: {total}, total pages: {pages}")

        sort_column = getattr(Client, sort_by, Client.id)
        sort_column = desc(sort_column) if order.lower(
        ) == "desc" else asc(sort_column)
        items = query.order_by(sort_column).offset(
            (page - 1) * per_page).limit(per_page).all()
        logger.debug(
            f"Fetched clients from DB: {[{'id': c.id, 'email': c.email} for c in items]}")

        # Serialización correcta
        client_schema = clientchema(many=True)
        items_dict = client_schema.dump(items)
        logger.debug(f"Serialized client data: {items_dict}")

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": pages,
            "items": items_dict
        }


def create_client(data):
    with session_scope() as session:
        existing = session.scalar(select(Client).where(
            Client.email == data.get("email")))
        if existing:
            logger.warning(
                f"Attempted to create duplicate email: {data.get('email')}")
            raise ValueError(f"Email '{data.get('email')}' already exists.")

        client = Client(**data)
        session.add(client)
        session.commit()
        session.refresh(client)
        logger.info(f"Created client: id={client.id}, email={client.email}")

        # serializar aquí mismo
        client_dict = clientchema.dump(client)
        return client_dict


def get_client(client_id):
    with session_scope() as session:
        client = session.get(Client, client_id)
        if not client or client.is_deleted:
            logger.warning(f"Client not found: id={client_id}")
            raise ValueError(f"Client with id {client_id} not found.")
        logger.info(f"Retrieved client: id={client.id}")
        return clientchema().dump(client)


def update_client(client_id, data, current_user=None):
    with session_scope() as session:
        client = session.get(Client, client_id)
        if not client or client.is_deleted:
            logger.warning(f"Client not found for update: id={client_id}")
            raise ValueError(f"Client with id {client_id} not found.")
        for key, value in data.items():
            setattr(client, key, value)
        if current_user:
            client.updated_by = current_user
        try:
            session.commit()
            session.refresh(client)
            logger.info(f"Updated client: id={client.id}")
        except IntegrityError:
            session.rollback()
            logger.error(f"IntegrityError on client update: id={client.id}")
            raise ValueError("Email already exists.")
        return clientchema().dump(client)


def delete_client(client_id, current_user=None):
    with session_scope() as session:
        client = session.get(Client, client_id)
        if not client or client.is_deleted:
            logger.warning(
                f"Client not found or already deleted: id={client_id}")
            raise ValueError(f"Client with id {client_id} not found.")
        client.is_deleted = True
        client.deleted_at = datetime.utcnow()
        if current_user:
            client.updated_by = current_user
        session.commit()
        logger.info(f"Soft-deleted client: id={client.id}")
        return clientchema().dump(client)
