"""
============================================================
    Archivo: client.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Modelo para la administración de un clientes
    Fecha de creación: Octubre, 2025
    Última modificación: Octubre, 2025
============================================================
"""
from app.db import db

from sqlalchemy import Index
from datetime import datetime


class Client(db.Model):
    __tablename__ = "client"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.String(255), nullable=True)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    deleted_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)
    created_by = db.Column(db.String(50), nullable=True)
    updated_by = db.Column(db.String(50), nullable=True)

    __table_args__ = (
        Index("idx_last_first", "last_name", "first_name"),
    )

    def __repr__(self):
        return f"<Client {self.id} - {self.first_name} {self.last_name}>"
