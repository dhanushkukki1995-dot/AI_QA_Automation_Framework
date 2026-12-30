import json

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from referencing import Registry
from requests import Response

from config.settings.framework_config import PROJECT_ROOT
from core.exceptions import APISchemaError
from tests.api.validators.response_validator import ResponseValidator


class SchemaValidator:
    """Reusable JSON schema validation."""

    SCHEMA_ROOT = PROJECT_ROOT / "tests" / "api" / "schemas"

    @staticmethod
    def load_schema(relative_path: str):
        root = SchemaValidator.SCHEMA_ROOT.resolve()

        try:
            schema_path = (root / relative_path).resolve()

            if not schema_path.is_relative_to(root):
                raise APISchemaError("Invalid schema path")

            if schema_path.suffix.lower() != ".json":
                raise APISchemaError("Schema must be a JSON file")

            with schema_path.open("r", encoding="utf-8") as file:
                schema = json.load(file)

        except (OSError, ValueError, TypeError, RuntimeError) as error:
            raise APISchemaError("Unable to load JSON schema") from error

        if not isinstance(schema, dict):
            raise APISchemaError("Invalid schema object")

        return schema

    @staticmethod
    def validate_json(data, schema: dict):
        try:
            Draft202012Validator.check_schema(schema)

            validator = Draft202012Validator(
                schema, registry=Registry(), format_checker=Draft202012Validator.FORMAT_CHECKER
            )

            error = next(validator.iter_errors(data), None)

        except SchemaError as error:
            raise APISchemaError("Invalid JSON schema definition") from error

        except Exception as error:
            raise APISchemaError("Unable to evaluate JSON schema") from error

        if error is not None:
            field = ".".join(str(item) for item in error.absolute_path) or "<root>"

            raise APISchemaError(f"Schema validation failed | Field: {field} | Rule: {error.validator}")

    @staticmethod
    def validate_response(response: Response, schema: dict):
        data = ResponseValidator.get_json_body(response)

        SchemaValidator.validate_json(data, schema)

    @staticmethod
    def validate_response_from_file(response: Response, relative_path: str):
        schema = SchemaValidator.load_schema(relative_path)

        SchemaValidator.validate_response(response, schema)

    @staticmethod
    def validate_json_from_file(data, relative_path: str):
        schema = SchemaValidator.load_schema(relative_path)

        SchemaValidator.validate_json(data, schema)
