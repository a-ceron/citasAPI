from flask_restx import fields as restx_fields
from marshmallow import fields as ma_fields

def schema_to_model(api, schema):
    model_fields = {}
    for name, field in schema.fields.items():
        if isinstance(field, ma_fields.Str):
            model_fields[name] = restx_fields.String(required=field.required)
        elif isinstance(field, ma_fields.Int):
            model_fields[name] = restx_fields.Integer(required=field.required)
        elif isinstance(field, ma_fields.Float):
            model_fields[name] = restx_fields.Float(required=field.required)
        elif isinstance(field, ma_fields.Bool):
            model_fields[name] = restx_fields.Boolean(required=field.required)
        elif isinstance(field, ma_fields.DateTime):
            model_fields[name] = restx_fields.String(required=field.required, description="ISO8601 datetime")
        # Agrega otros tipos según necesites
    return api.model(schema.__class__.__name__, model_fields)
