from marshmallow import Schema, fields, validate
from datetime import date, datetime


class FlexibleDateTime(fields.Field):
    """Convierte date/datetime o string a ISO 8601 sin fallar"""

    def _serialize(self, value, attr, obj, **kwargs):
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        if isinstance(value, str):
            return value
        return None


class RecordSchema(Schema):
    id = fields.Int(dump_only=True)
    client_id = fields.Int(required=True)
    procedure_id = fields.Int(required=True)
    employee_id = fields.Int(required=True)
    cost = fields.Float(required=True)
    payment_method = fields.Str(
        required=True, validate=validate.Length(max=50))
    requires_invoice = fields.Bool(required=True)
    registered_by = fields.Str(allow_none=True)
    timestamp = FlexibleDateTime(dump_only=True)
    notes = fields.Str(allow_none=True)
