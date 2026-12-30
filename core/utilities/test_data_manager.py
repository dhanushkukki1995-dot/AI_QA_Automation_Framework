"""Load suite-specific JSON data and look up test cases by ID."""
import json

from config.settings.framework_config import PROJECT_ROOT
from core.exceptions import TestDataError
from core.exceptions.exception_handler import ExceptionHandler
from core.logging.logger_utils import LoggerUtils


class TestDataManager:
    logger = LoggerUtils.get_logger("TestDataManager")

    @classmethod
    def _load_json(cls, relative_path):
        try:
            # Keep logical paths such as ui/login_data.json stable across suite moves.
            module, _, filename = str(relative_path).replace('\\', "/").partition("/")
            if module not in {"ui", "api", "ai"} or not filename:
                raise TestDataError("Expected a suite and a relative JSON path")
            data_root = (PROJECT_ROOT / "tests" / module / "test_data").resolve()
            file_path = (data_root / filename).resolve()
            if not file_path.is_relative_to(data_root):
                raise TestDataError("Test data path must be inside test_data")
            with file_path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except (OSError, ValueError, TypeError, RuntimeError) as error:
            raise TestDataError("Unable to load JSON test data") from error

    @classmethod
    def load_json(cls, relative_path):
        with ExceptionHandler.guard(operation="Load JSON test data", module="TestDataManager"):
            return cls._load_json(relative_path)

    @classmethod
    def get_test_case(cls, relative_path, test_case_id):
        with ExceptionHandler.guard(operation="Retrieve test case data", module="TestDataManager"):
            test_data = cls._load_json(relative_path)
            if not isinstance(test_data, dict):
                raise TestDataError("Test data must contain a JSON object")
            if not isinstance(test_case_id, str) or test_case_id not in test_data:
                raise TestDataError("Requested test case was not found")
            return test_data[test_case_id]
