# app/models/__init__.py
from .client import Client
from .employee import Employee
from .procedure import Procedure
from .record import Record

__all__ = ["Client", "Employee", "Procedure", "Record"]
