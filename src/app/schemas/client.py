from marshmallow import Schema, fields, validate, validates, ValidationError
import re


class clientchema(Schema):
    id = fields.Int(dump_only=True)
    first_name = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50),
        data_key="first_name"  # Correcto aquí
    )
    last_name = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50),
        data_key="last_name"
    )
    email = fields.Email(
        required=True,
        validate=validate.Length(max=120)
    )
    phone = fields.Str(
        required=True,
        validate=validate.Length(min=7, max=20),
        data_key="phone"  # Correcto aquí
    )
    address = fields.Str(
        validate=validate.Length(max=255),
        allow_none=True,
        data_key="address"
    )
    created_at = fields.DateTime(dump_only=True, data_key="createdAt")
    updated_at = fields.DateTime(dump_only=True, data_key="updatedAt")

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
