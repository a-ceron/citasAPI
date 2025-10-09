from marshmallow import Schema, fields, validate, validates, ValidationError
import re
from marshmallow import fields
from datetime import date, datetime


class FlexibleDateTime(fields.Field):
    """Convierte date/datetime o string a ISO 8601 sin fallar"""

    def _serialize(self, value, attr, obj, **kwargs):
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        if isinstance(value, str):
            return value
        return None


class EmployeeSchema(Schema):
    id = fields.Int(dump_only=True)
    first_name = fields.Str(
        required=True, validate=validate.Length(min=1, max=50))
    last_name = fields.Str(
        required=True, validate=validate.Length(min=1, max=50))
    email = fields.Email(required=True, validate=validate.Length(max=120))
    phone = fields.Str(required=True, validate=validate.Length(min=7, max=20))
    role = fields.Str(required=True, validate=validate.OneOf(
        ["doctor", "nurse", "admin"]))
    license_number = fields.Str(
        validate=validate.Length(max=50), allow_none=True)
    specialty = fields.Str(validate=validate.Length(max=100), allow_none=True)
    hired_date = FlexibleDateTime(required=True)
    is_active = fields.Bool(required=True)
    created_at = FlexibleDateTime(dump_only=True)
    updated_at = FlexibleDateTime(dump_only=True)

    PHONE_REGEX = re.compile(r"^\+?\d{7,20}$")

    @validates("first_name")
    def validate_first_name(self, value, **kwargs):
        if not value.isalpha():
            raise ValidationError("first_name must contain only letters.")

    @validates("last_name")
    def validate_last_name(self, value, **kwargs):
        if not value.isalpha():
            raise ValidationError("last_name must contain only letters.")

    @validates("phone")
    def validate_phone(self, value, **kwargs):
        if not self.PHONE_REGEX.match(value):
            raise ValidationError(
                "phone must be 7-20 digits and can start with +")
