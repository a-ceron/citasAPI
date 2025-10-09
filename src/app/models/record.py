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

from app.models.client import Client
from app.models.employee import Employee
from app.models.procedure import Procedure

from datetime import datetime


class Record(db.Model):
    __tablename__ = "records"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey(
        "client.id"), nullable=False)
    procedure_id = db.Column(db.Integer, db.ForeignKey(
        "procedures.id"), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey(
        "employees.id"), nullable=False)
    cost = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), nullable=False)
    requires_invoice = db.Column(db.Boolean, default=False, nullable=False)
    registered_by = db.Column(db.String(50), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    client = db.relationship("Client")
    procedure = db.relationship("Procedure")
    employee = db.relationship("Employee")

    def __repr__(self):
        return f"<Record {self.id} - client {self.client_id} - procedure {self.procedure_id}>"
