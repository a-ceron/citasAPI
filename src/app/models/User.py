"""
============================================================
    Archivo: User.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Modelo base para la creación de accesos
    Fecha de creación: Octubre, 2025
    Última modificación: Octubre, 2025
============================================================
"""
from app.db import db

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


class UserBase(db.Model):
    __abstract__ = True  # No se crea tabla
    password_hash = db.Column(db.String(128), nullable=True)
    created_at = db.Column(
        db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
