"""File: conftest.py
Module: Framework configuration
Description: Shared configuration, fixtures and execution hooks for UI, API and AI.
"""
import json
import re

import pytest
from playwright.sync_api import sync_playwright

from ai.clients.ollama_client import OllamaClient
from api.clients.base_api_client import BaseAPIClient
from api.services.ecommerce.dummyjson.auth_service import AuthService
from api.services.ecommerce.dummyjson.product_service import ProductService
from api.services.ecommerce.dummyjson.user_service import UserService
from config.settings.framework_config import (
    CLEAR_ARTIFACTS_BEFORE_RUN,
    DEFAULT_API_TIMEOUT_SECONDS,
    DEFAULT_APPLICATION,
    DEFAULT_BROWSER,
    DEFAULT_DOMAIN,
    DEFAULT_ENVIRONMENT,
    DEFAULT_LOG_LEVEL,
    DEFAULT_MODE,
    DEFAULT_TIMEOUT,
    DEFAULT_VIDEO_MODE,
    DOMAIN_CONFIG_DIR,
    SCREENSHOT_DIR,
    SCREENSHOT_FULL_PAGE,
    SCREENSHOT_ON_FAILURE,
    SCREENSHOT_TIMEOUT,
    SUPPORTED_BROWSERS,
    SUPPORTED_LOG_LEVELS,
    SUPPORTED_MODES,
    SUPPORTED_VIDEO_MODES,
    VIDEO_DIR,
    VIDEO_HEIGHT,
    VIDEO_WIDTH,
)
from core.exceptions import ConfigurationError
from core.exceptions.exception_handler import ExceptionHandler
from core.logging.logger_utils import LoggerUtils
from core.utilities.artifact_utils import ArtifactUtils
from core.utilities.screenshot_utils import ScreenshotUtils
from core.utilities.video_utils import VideoUtils
from ui.pages.cart_page import CartPage
from ui.pages.checkout_page import CheckoutPage
from ui.pages.inventory_page import InventoryPage
from ui.pages.login_page import LoginPage

# ==========================================
# COMMAND LINE EXECUTION OPTIONS
# ==========================================


def pytest_addoption(parser):
    group = parser.getgroup("framework")

    group.addoption(
        "--domain",
        action="store",
        default=DEFAULT_DOMAIN,
        help="Select application domain",
    )

    group.addoption(
        "--application",
        action="store",
        default=DEFAULT_APPLICATION,
        help="Select application",
    )

    group.addoption(
        "--environment",
        action="store",
        default=DEFAULT_ENVIRONMENT,
        help="Select environment",
    )

    group.addoption(
        "--browser",
        action="store",
        default=DEFAULT_BROWSER,
        choices=SUPPORTED_BROWSERS,
        help="Select browser",
    )

    group.addoption(
        "--mode",
        action="store",
        default=DEFAULT_MODE,
        choices=SUPPORTED_MODES,
        help="Select headed or headless mode",
    )

    group.addoption(
        "--video",
        action="store",
        default=DEFAULT_VIDEO_MODE,
        choices=SUPPORTED_VIDEO_MODES,
        help="Select video recording mode",
    )

    group.addoption(
        "--keep-artifacts",
        action="store_true",
        default=False,
        help="Preserve artifacts from previous executions",
    )

    group.addoption(
        "--framework-log-level",
        action="store",
        default=DEFAULT_LOG_LEVEL,
        choices=SUPPORTED_LOG_LEVELS,
        help="Select framework logging level",
    )


# ==========================================
# CLEAN PREVIOUS EXECUTION ARTIFACTS
# ==========================================

@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session):
    # Do not delete artifacts during test collection
    if session.config.getoption("collectonly"): return
    # Preserve artifacts when explicitly requested
    if session.config.getoption("--keep-artifacts"): return
    # Prevent cleanup inside parallel workers
    if hasattr(session.config, "workerinput"): return
    if CLEAR_ARTIFACTS_BEFORE_RUN:
        try:
            ArtifactUtils.clear_execution_artifacts()
            print("\n[FRAMEWORK] Previous screenshots, videos and logs cleared.")
        except Exception as error:
            ExceptionHandler._handle_safely(error, "Clear execution artifacts", "Session")
            pytest.exit("Artifact cleanup failed", returncode=1)

# ==========================================
# CENTRAL CONFIGURATION FIXTURE
# ==========================================


@pytest.fixture(scope="session")
def settings(pytestconfig):
    with ExceptionHandler.guard(operation="Resolve environment settings", module="Configuration"):
        return _resolve_settings(pytestconfig)


def _resolve_settings(pytestconfig):
    domain = pytestconfig.getoption("--domain")
    application = pytestconfig.getoption("--application")
    environment = pytestconfig.getoption("--environment")

    for name in (domain, application, environment):
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", name):
            raise ConfigurationError("Invalid domain, application or environment identifier")

    try:
        root = DOMAIN_CONFIG_DIR.resolve()
        domain_file = (root / f"{domain}.json").resolve()
        if not domain_file.is_relative_to(root):
            raise ConfigurationError("Domain configuration path is outside config/domains")
        with domain_file.open("r", encoding="utf-8") as file:
            domain_config = json.load(file)
    except (OSError, ValueError, RuntimeError) as error:
        raise ConfigurationError("Unable to load domain configuration") from error

    if not isinstance(domain_config, dict):
        raise ConfigurationError("Domain configuration must be a JSON object")
    applications = domain_config.get("applications")
    if not isinstance(applications, dict) or application not in applications:
        raise ConfigurationError("Application is not configured for the selected domain")
    application_config = applications[application]
    if not isinstance(application_config, dict):
        raise ConfigurationError("Invalid application configuration")
    environments = application_config.get("environments")
    if not isinstance(environments, dict) or environment not in environments:
        raise ConfigurationError("Environment is not configured for the selected application")
    environment_config = environments[environment]
    if not isinstance(environment_config, dict):
        raise ConfigurationError("Invalid environment configuration")
    base_url = environment_config.get("base_url")
    if not isinstance(base_url, str) or not base_url.strip():
        raise ConfigurationError("base_url is missing or invalid")
    timeout = environment_config.get("timeout", DEFAULT_TIMEOUT)
    if type(timeout) is not int or timeout <= 0:
        raise ConfigurationError("Timeout must be a positive integer in milliseconds")

    application_type = application_config.get("type", "ui")
    if application_type not in ("ui", "api", "hybrid", "ai"):
        raise ConfigurationError("Invalid application type")
    api_timeout = environment_config.get("api_timeout_seconds", DEFAULT_API_TIMEOUT_SECONDS)
    if type(api_timeout) is not int or api_timeout <= 0:
        raise ConfigurationError("API timeout must be a positive integer in seconds")
    headers = environment_config.get("default_headers", {})
    if not isinstance(headers, dict) or any(
        not isinstance(key, str) or not isinstance(value, str) for key, value in headers.items()
    ):
        raise ConfigurationError("API headers must contain string keys and values")
    verify_ssl = environment_config.get("verify_ssl", True)
    if type(verify_ssl) is not bool:
        raise ConfigurationError("verify_ssl must be a boolean")

    # AI application configuration
    ai_settings = {}
    if application_type == "ai":
        model = environment_config.get("model")
        temperature = environment_config.get("temperature", 0)
        stream = environment_config.get("stream", False)
        if not isinstance(model, str) or not model.strip():
            raise ConfigurationError("AI model is missing or invalid")
        if type(temperature) not in (int, float) or not 0 <= temperature <= 2:
            raise ConfigurationError("AI temperature must be between 0 and 2")
        if stream is not False:
            raise ConfigurationError("AI streaming is not supported")
        ai_settings = {"model": model, "temperature": temperature, "stream": stream}
    return {
        **ai_settings,
        "application_type": application_type,
        "api_timeout_seconds": api_timeout,
        "default_headers": headers.copy(),
        "verify_ssl": verify_ssl,
        # Application configuration
        "domain": domain,
        "application": application,
        "environment": environment,
        "base_url": base_url,
        # Browser configuration
        "timeout": timeout,
        "browser": pytestconfig.getoption("--browser"),
        "mode": pytestconfig.getoption("--mode"),
        # Screenshot configuration
        "screenshot_on_failure": SCREENSHOT_ON_FAILURE,
        "screenshot_full_page": SCREENSHOT_FULL_PAGE,
        "screenshot_timeout": SCREENSHOT_TIMEOUT,
        "screenshot_dir": SCREENSHOT_DIR,
        # Video configuration
        "video_mode": pytestconfig.getoption("--video"),
        "video_dir": VIDEO_DIR,
        "video_width": VIDEO_WIDTH,
        "video_height": VIDEO_HEIGHT,
        # Logging configuration
        "log_level": pytestconfig.getoption("--framework-log-level"),
        "worker_id": getattr(pytestconfig, "workerinput", {}).get("workerid", "main"),
    }


# ==========================================
# CENTRALIZED LOGGER FIXTURE
# ==========================================


@pytest.fixture(scope="session", autouse=True)
def framework_logger(settings):
    with ExceptionHandler.guard("Initialize logger", "Logging"):
        logger = LoggerUtils.initialize_logger(settings)

    logger.info("=" * 60)

    logger.info("AI QA Automation Framework - Execution Started")

    logger.info("Domain: %s", settings["domain"])

    logger.info("Application: %s", settings["application"])

    logger.info("Environment: %s", settings["environment"])

    logger.info("Browser: %s", settings["browser"])

    logger.info("Execution Mode: %s", settings["mode"])

    logger.info("Video Mode: %s", settings["video_mode"])

    logger.info("Log Level: %s", settings["log_level"])

    logger.info("=" * 60)

    try:
        yield logger

    finally:
        logger.info("=" * 60)

        logger.info("AI QA Automation Framework - Execution Completed")

        logger.info("=" * 60)

        LoggerUtils.close_logger()


# ==========================================
# TEST EXECUTION LOGGING
# ==========================================


@pytest.fixture(autouse=True)
def test_execution_logger(request, framework_logger):
    framework_logger.info("TEST STARTED: %s", request.node.nodeid)

    yield


# ==========================================
# PLAYWRIGHT ENGINE
# ==========================================


@pytest.fixture(scope="session")
def playwright_engine(framework_logger):
    framework_logger.debug("Initializing Playwright engine")

    with (
        ExceptionHandler.guard("Manage Playwright engine", "Playwright"),
        sync_playwright() as playwright,
    ):
        yield playwright

    framework_logger.debug("Playwright engine stopped")


# ==========================================
# BROWSER MANAGEMENT
# ==========================================


@pytest.fixture(scope="session")
def browser(playwright_engine, settings, framework_logger):
    framework_logger.info("Launching %s browser in %s mode", settings["browser"], settings["mode"])

    browser_type = getattr(playwright_engine, settings["browser"])

    with ExceptionHandler.guard("Launch browser", "Browser"):
        browser = browser_type.launch(headless=(settings["mode"] == "headless"))

    try:
        yield browser

    finally:
        framework_logger.info("Closing browser")

        with ExceptionHandler.guard("Close browser", "Browser"):
            browser.close()


# ==========================================
# BROWSER CONTEXT AND VIDEO MANAGEMENT
# ==========================================


@pytest.fixture
def page(browser, settings, request, framework_logger):
    framework_logger.debug("Creating new browser context")

    video_options = VideoUtils.get_video_options(settings)

    with ExceptionHandler.guard("Create browser context", "Browser"):
        context = browser.new_context(**video_options)

    video = None

    try:
        page = context.new_page()

        page.set_default_timeout(settings["timeout"])

        video = page.video

        framework_logger.debug("New browser page created")

        yield page

    finally:
        framework_logger.debug("Closing browser context")

        # Closing the context finalizes the video
        with ExceptionHandler.guard("Close browser context", "Browser"):
            context.close()

        # Retrieve test execution reports
        setup_report = getattr(request.node, "rep_setup", None)

        call_report = getattr(request.node, "rep_call", None)

        # Preserve videos for unsuccessful tests
        failed = setup_report is None or not setup_report.passed or call_report is None or not call_report.passed

        try:
            video_path = VideoUtils.process_video(
                video=video, test_name=request.node.name, settings=settings, failed=failed
            )

            if video_path:
                # Associate the finalized video
                # with the current test scenario.

                request.node.framework_video_path = str(video_path)

                framework_logger.info("Video saved: %s", video_path)

        except Exception as error:
            request.node.framework_video_error = True

            _record_artifact_error(request.node, error, "Process failure video")


# ==========================================
# PAGE OBJECT FIXTURES
# ==========================================


@pytest.fixture
def login_page(page):
    return LoginPage(page)

@pytest.fixture
def inventory_page(page) -> InventoryPage:
    return InventoryPage(page)

@pytest.fixture
def cart_page(page) -> CartPage:
    return CartPage(page)

@pytest.fixture
def checkout_page(page) -> CheckoutPage:
    return CheckoutPage(page)
# ==========================================
# TEST RESULT AND SCREENSHOT HOOK
# ==========================================


def _record_artifact_error(item, error, operation):
    details = ExceptionHandler._handle_safely(error, operation, "Artifacts")
    if details is not None:
        if not hasattr(item, "framework_artifact_errors"):
            item.framework_artifact_errors = []
        item.framework_artifact_errors.append(details)


@pytest.hookimpl(hookwrapper=True, trylast=True)
def pytest_runtest_makereport(item, call):
    outcome = yield

    report = outcome.get_result()

    # Store execution reports for video processing
    setattr(item, f"rep_{report.when}", report)

    logger = LoggerUtils.get_logger("TestExecution")

    # Log test execution results
    if report.failed:
        logger.error("TEST FAILED [%s]: %s", report.when, item.nodeid)

    elif report.when == "call" and report.passed:
        logger.info("TEST PASSED: %s | Duration: %.2f seconds", item.nodeid, report.duration)

    elif report.skipped:
        logger.warning("TEST SKIPPED [%s]: %s", report.when, item.nodeid)

    # Store one structured record per failed phase; do not change pytest outcomes.
    if report.failed and call.excinfo is not None:
        error = call.excinfo.value
        if isinstance(error, Exception):
            details = ExceptionHandler._handle_safely(error, f"Pytest {report.when}", "Pytest")
        elif isinstance(error, pytest.fail.Exception):
            details = {
                "category": "VALIDATION",
                "error_code": "VALIDATION_ERROR",
                "exception_type": type(error).__name__,
                "message": "Test explicitly failed.",
                "operation": f"Pytest {report.when}",
                "module": "Pytest",
            }
            ExceptionHandler._log_exception(details)
        else:
            details = None
        if details is not None:
            details = dict(details, phase=report.when)
            if not hasattr(item, "framework_exception_details"):
                item.framework_exception_details = {}
            item.framework_exception_details[report.when] = details
            report.framework_exception_details = details

    # Capture screenshots only for test execution failures
    if report.when != "call" or not report.failed:
        return

    fixtures = getattr(item, "funcargs", {})

    page = fixtures.get("page")
    settings = fixtures.get("settings")

    # Ignore non-UI tests
    if page is None or settings is None:
        return

    try:
        screenshot_path = ScreenshotUtils.capture_screenshot(page=page, test_name=item.name, settings=settings)

        if screenshot_path:
            logger.info("Failure screenshot saved: %s", screenshot_path)

            report.sections.append(("Failure Screenshot", str(screenshot_path)))

    except Exception as error:
        _record_artifact_error(item, error, "Capture failure screenshot")
        report.sections.append(("Screenshot Capture Error", "Screenshot capture failed."))


# ==========================================
# FRAMEWORK PLUGINS
# ==========================================

pytest_plugins = ["hooks.reporting_hooks"]

# ============================================================
# API FIXTURES
# ============================================================


@pytest.fixture(scope="function")
def api_client(settings):
    """Create an independent API client for each test."""

    with BaseAPIClient(settings) as client:
        yield client


@pytest.fixture(scope="function")
def product_service(api_client):
    """Provide the product API service."""

    return ProductService(api_client)


@pytest.fixture(scope="function")
def user_service(api_client):
    """Provide the user API service."""

    return UserService(api_client)


@pytest.fixture(scope="function")
def auth_service(api_client):
    """Provide the authentication API service."""

    return AuthService(api_client)

# AI CLIENT FIXTURE
@pytest.fixture(scope="function")
def ollama_client(api_client: BaseAPIClient) -> OllamaClient:
    """Provide a reusable Ollama client for each AI scenario."""
    return OllamaClient(api_client)