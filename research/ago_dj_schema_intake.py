"""Research-only schema and semantic intake. Requires jsonschema 4.x."""
from jsonschema import Draft202012Validator, FormatChecker
from ago_dj_advisory_validator import validate

def intake(request, response, request_schema, response_schema, **context):
    invalid = {"status": "INVALID_INPUT", "executionAllowed": False}
    try:
        for schema, instance in ((request_schema, request), (response_schema, response)):
            Draft202012Validator.check_schema(schema)
            if not Draft202012Validator(schema, format_checker=FormatChecker()).is_valid(instance):
                return invalid
        return validate(request, response, **context)
    except Exception:
        return invalid
