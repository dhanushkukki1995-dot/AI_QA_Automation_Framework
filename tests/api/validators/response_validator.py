from requests import Response

from core.exceptions import APIResponseError, ValidationError


class ResponseValidator:
    """Reusable assertions for API responses."""

    # ==========================================
    # STATUS CODE VALIDATION
    # ==========================================

    @staticmethod
    def validate_status_code(response: Response, expected_status: int):
        if response.status_code != expected_status:
            raise ValidationError(f"Expected status: {expected_status}, Actual status: {response.status_code}")

    @staticmethod
    def validate_expected_response(response, expected, list_path=None):
        """Validate an API response against external test data."""

        from tests.api.validators.schema_validator import SchemaValidator

        ResponseValidator.validate_status_code(response, expected["status_code"])

        ResponseValidator.validate_content_type(response, "application/json")

        if "schema" in expected:
            SchemaValidator.validate_response_from_file(response, expected["schema"])

        body = ResponseValidator.get_json_body(response)

        for field, value in expected.get("fields", {}).items():
            actual = ResponseValidator.get_json_value(response, field)

            assert type(actual) is type(value) and actual == value, f"Unexpected value for response field: {field}"

        for field in expected.get("required_fields", []):
            ResponseValidator.get_json_value(response, field)

        collection_path = expected.get("list_path", list_path)

        collection = ResponseValidator.get_json_value(response, collection_path) if collection_path else body

        if expected.get("non_empty"):
            assert collection, "Expected response data is empty"

        if "list_size" in expected:
            assert isinstance(collection, list), "Expected response collection to be a list"

            assert len(collection) == expected["list_size"], (
                f"Expected {expected['list_size']} items, but received {len(collection)}"
            )

        if "contains" in expected:
            assert expected["contains"] in collection, "Expected value is missing from response"

        if "item_fields" in expected:
            assert isinstance(collection, list)
            assert collection, "Expected collection is empty"

            for item in collection:
                assert isinstance(item, dict)

                for field, value in expected["item_fields"].items():
                    assert field in item, f"Missing collection item field: {field}"

                    assert item[field] == value, f"Unexpected collection item field: {field}"

    # ==========================================
    # RESPONSE TIME VALIDATION
    # ==========================================

    @staticmethod
    def validate_response_time(response: Response, max_seconds: float):
        actual_seconds = response.elapsed.total_seconds()

        if actual_seconds > max_seconds:
            raise ValidationError(f"Expected response time: <= {max_seconds}s, Actual: {actual_seconds:.3f}s")

    # ==========================================
    # HEADER VALIDATION
    # ==========================================

    @staticmethod
    def validate_header_exists(response: Response, header_name: str):
        if header_name not in response.headers:
            raise ValidationError(f"Missing response header: {header_name}")

    @staticmethod
    def validate_header_value(response: Response, header_name: str, expected_value: str):
        ResponseValidator.validate_header_exists(response, header_name)

        if response.headers[header_name] != expected_value:
            raise ValidationError(f"Header value mismatch: {header_name}")

    @staticmethod
    def validate_content_type(response: Response, expected_type: str = "application/json"):
        actual_type = response.headers.get("Content-Type", "").split(";")[0].strip().lower()

        if actual_type != expected_type.strip().lower():
            raise ValidationError("Unexpected content type")

    # ==========================================
    # JSON RESPONSE MANAGEMENT
    # ==========================================

    @staticmethod
    def get_json_body(response: Response):
        try:
            return response.json()

        except ValueError as error:
            raise APIResponseError("Response does not contain valid JSON") from error

    @staticmethod
    def get_json_value(response: Response, path: str):
        value = ResponseValidator.get_json_body(response)

        if not isinstance(path, str) or not path.strip():
            raise ValidationError("Invalid JSON field path")

        for key in path.split("."):
            if isinstance(value, dict) and key in value:
                value = value[key]

            elif isinstance(value, list) and key.isascii() and key.isdigit() and int(key) < len(value):
                value = value[int(key)]

            else:
                raise ValidationError(f"JSON field not found: {path}")

        return value

    # ==========================================
    # JSON FIELD VALIDATION
    # ==========================================

    @staticmethod
    def validate_json_value(response: Response, path: str, expected_value):
        actual_value = ResponseValidator.get_json_value(response, path)

        if actual_value != expected_value or isinstance(actual_value, bool) != isinstance(expected_value, bool):
            raise ValidationError(f"JSON value mismatch: {path}")

    @staticmethod
    def validate_json_field_exists(response: Response, path: str):
        ResponseValidator.get_json_value(response, path)

    @staticmethod
    def validate_json_field_type(response: Response, path: str, expected_type):
        actual_value = ResponseValidator.get_json_value(response, path)

        allowed_types = expected_type if isinstance(expected_type, tuple) else (expected_type,)

        if type(actual_value) not in allowed_types:
            raise ValidationError(f"Unexpected data type: {path}")

    @staticmethod
    def validate_json_contains(response: Response, path: str, expected_value):
        actual_value = ResponseValidator.get_json_value(response, path)

        try:
            contains = expected_value in actual_value

        except TypeError:
            contains = False

        if not contains:
            raise ValidationError(f"Expected content not found: {path}")

    @staticmethod
    def validate_json_not_empty(response: Response, path: str):
        actual_value = ResponseValidator.get_json_value(response, path)

        if not isinstance(actual_value, (str, list, dict)) or not actual_value:
            raise ValidationError(f"JSON field is empty or invalid: {path}")

    @staticmethod
    def validate_json_list_size(response: Response, path: str, expected_size: int):
        actual_value = ResponseValidator.get_json_value(response, path)

        if not isinstance(actual_value, list):
            raise ValidationError(f"JSON field is not a list: {path}")

        if len(actual_value) != expected_size:
            raise ValidationError(f"Expected list size: {expected_size}, Actual: {len(actual_value)}")
