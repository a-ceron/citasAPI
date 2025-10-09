"""
============================================================
    Archivo: employees.py
    Proyecto: API Flask con SQLAlchemy y Docker
    Descripción: Modelo de un empleado
    Autor: aceron
    Fecha de creación: Octubre, 2025
    Última modificación: Octubre, 2025
============================================================
"""
from app.db import db
from app.models.User import UserBase, datetime

from sqlalchemy import Index


class Employee(UserBase):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    license_number = db.Column(db.String(50), nullable=True)
    specialty = db.Column(db.String(100), nullable=True)
    hired_date = db.Column(db.Date, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    deleted_at = db.Column(db.DateTime, default=datetime.utcnow,
                           onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("idx_employee_last_first", "last_name", "first_name"),
    )

    def __repr__(self):
        return f"<Employee {self.id} - {self.first_name} {self.last_name}>"
