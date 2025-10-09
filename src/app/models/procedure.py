"""
============================================================
    Archivo: procedure.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Modelo para el almacenamiento de procedimientos clinicos 
    Autor: aceron
    Fecha de creación: Octubre, 2025
    Última modificación: Octubre, 2025
============================================================
"""
from app.db import db

from sqlalchemy import Index
from datetime import datetime


class Procedure(db.Model):
    __tablename__ = "procedures"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    suggested_cost = db.Column(db.Float, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("idx_procedure_name", "name"),
    )

    def __repr__(self):
        return f"<Procedure {self.id} - {self.name}>"
