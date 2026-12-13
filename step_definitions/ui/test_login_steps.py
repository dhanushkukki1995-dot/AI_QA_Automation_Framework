
from ui.pages.login_page import LoginPage
from pytest_bdd import given, parsers, scenarios, then, when
from core.logging.logger_utils import LoggerUtils
from core.utilities.test_data_manager import TestDataManager

# ==========================================
# FEATURE FILE REGISTRATION
# ==========================================

scenarios("ui/login.feature")

# ==========================================
# TEST CONFIGURATION
# ==========================================

LOGIN_DATA_FILE = "ui/login_data.json"

logger = LoggerUtils.get_logger("LoginSteps")

# ==========================================
# GIVEN
# ==========================================


@given("the user opens the SauceDemo application")
def open_saucedemo(login_page: LoginPage, settings):
    logger.info("Opening SauceDemo application")

    login_page.open(settings["base_url"])


# ==========================================
# WHEN
# ==========================================


@when(parsers.parse('the user logs in using test case "{test_case_id}"'))
def login_using_test_case(login_page: LoginPage, test_case_id):
    logger.info("Executing login test case: %s", test_case_id)

    test_data = TestDataManager.get_test_case(LOGIN_DATA_FILE, test_case_id)

    login_page.login(test_data["username"], test_data["password"])


# ==========================================
# THEN - SUCCESSFUL LOGIN
# ==========================================


@then("the user should see the products page")
def verify_products_page(login_page: LoginPage):
    login_page.verify_products_page()


# ==========================================
# THEN - UNSUCCESSFUL LOGIN
# ==========================================


@then(parsers.parse('the user should see the expected login error for "{test_case_id}"'))
def verify_login_error(login_page: LoginPage, test_case_id):
    test_data = TestDataManager.get_test_case(LOGIN_DATA_FILE, test_case_id)

    if test_data["expected_result"] != "failure":
        raise ValueError(f"Test case {test_case_id} is not configured as a negative login scenario")

    expected_error = test_data["expected_error"]

    if not expected_error:
        raise ValueError(f"Expected error is missing for test case {test_case_id}")

    login_page.verify_login_error(expected_error)
