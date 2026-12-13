from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Default execution settings
DEFAULT_DOMAIN = "ecommerce"
DEFAULT_APPLICATION = "saucedemo"
DEFAULT_ENVIRONMENT = "qa"

# Browser configuration
DEFAULT_BROWSER = "chromium"
DEFAULT_MODE = "headed"
DEFAULT_TIMEOUT = 10000

# Supported execution options
SUPPORTED_BROWSERS = ["chromium", "firefox", "webkit"]
SUPPORTED_MODES = ["headed", "headless"]

# Configuration directories
DOMAIN_CONFIG_DIR = PROJECT_ROOT / "config" / "domains"

# Screenshot configuration
SCREENSHOT_ON_FAILURE = True
SCREENSHOT_FULL_PAGE = True
SCREENSHOT_TIMEOUT = 5000
SCREENSHOT_DIR = PROJECT_ROOT / "screenshots"

# Video configuration
DEFAULT_VIDEO_MODE = "retain-on-failure"

SUPPORTED_VIDEO_MODES = ["off", "on", "retain-on-failure"]

VIDEO_DIR = PROJECT_ROOT / "videos"

VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720

# Artifact cleanup configuration
CLEAR_ARTIFACTS_BEFORE_RUN = True

# ==========================================
# LOGGING CONFIGURATION
# ==========================================

LOG_DIR = PROJECT_ROOT / "logs"

DEFAULT_LOG_LEVEL = "INFO"

SUPPORTED_LOG_LEVELS = [
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
]

CONSOLE_LOGGING = True

FILE_LOGGING = True

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# API configuration
DEFAULT_API_TIMEOUT_SECONDS = 30
