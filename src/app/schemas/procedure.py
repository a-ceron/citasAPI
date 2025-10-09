from marshmallow import Schema, fields, validate, validates, ValidationError
from datetime import date, datetime


class FlexibleDateTime(fields.Field):
    """Convierte date/datetime o string a ISO 8601 sin fallar"""

    def _serialize(self, value, attr, obj, **kwargs):
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        if isinstance(value, str):
            return value
        return None


class ProcedureSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=100)
    )
    description = fields.Str(
        validate=validate.Length(max=500),
        allow_none=True
    )
    suggested_cost = fields.Float(required=True)
    duration_minutes = fields.Int(
        required=True,
        validate=validate.Range(min=1)
    )
    created_at = FlexibleDateTime(dump_only=True)
    updated_at = FlexibleDateTime(dump_only=True)

    @validates("name")
    def validate_name(self, value, **kwargs):
        if not value.replace(" ", "").isalnum():
            raise ValidationError(
                "name must contain only letters, numbers, and spaces.")

    @validates("suggested_cost")
    def validate_cost(self, value, **kwargs):
        if value < 0:
            raise ValidationError("suggested_cost must be non-negative.")

    @validates("duration_minutes")
    def validate_duration(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("duration_minutes must be greater than 0.")
