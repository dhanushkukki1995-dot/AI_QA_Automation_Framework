from urllib.parse import urlsplit

import requests
from requests import Response

from core.exceptions import APIAuthenticationError, APIRequestError, ConfigurationError
from core.exceptions.exception_handler import ExceptionHandler
from core.logging.logger_utils import LoggerUtils


class BaseAPIClient:
    """Reusable HTTP client for API automation."""

    def __init__(self, settings: dict):
        self.logger = LoggerUtils.get_logger("BaseAPIClient")

        with ExceptionHandler.guard(operation="Initialize API client", module="BaseAPIClient"):
            self.settings = settings
            self.base_url = settings["base_url"].rstrip("/")
            self.timeout = settings["api_timeout_seconds"]
            self.verify_ssl = settings["verify_ssl"]
            self.default_headers = dict(settings.get("default_headers", {}))

            parsed_url = urlsplit(self.base_url)

            if (
                parsed_url.scheme not in ("http", "https")
                or not parsed_url.hostname
                or parsed_url.username is not None
                or parsed_url.password is not None
                or parsed_url.query
                or parsed_url.fragment
            ):
                raise ConfigurationError("Invalid API base URL")

            if type(self.timeout) is not int or self.timeout <= 0:
                raise ConfigurationError("Invalid API timeout")

            if type(self.verify_ssl) is not bool:
                raise ConfigurationError("Invalid SSL setting")

            self.session = requests.Session()
            self.session.headers.update(self.default_headers)
            self.session.verify = self.verify_ssl

            self._closed = False
            self._auth_header = None

            self.logger.info("API client initialized")

    # ==========================================
    # URL MANAGEMENT
    # ==========================================

    def _build_url(self, endpoint: str) -> str:
        if not isinstance(endpoint, str) or not endpoint.strip():
            raise APIRequestError("Invalid API endpoint")

        parsed = urlsplit(endpoint)

        if (
            parsed.scheme
            or parsed.netloc
            or parsed.query
            or parsed.fragment
            or "\\" in endpoint
            or endpoint.startswith("//")
            or any(part in (".", "..") for part in endpoint.split("/"))
        ):
            raise APIRequestError("Only relative endpoints are allowed")

        return f"{self.base_url}/{endpoint.lstrip('/')}"

    # ==========================================
    # COMMON HTTP REQUEST
    # ==========================================

    def _request(
        self, method: str, endpoint: str, *, params=None, headers=None, json=None, data=None, timeout=None
    ) -> Response:

        with ExceptionHandler.guard(operation="Execute API request", module="BaseAPIClient"):
            if self._closed:
                raise APIRequestError("API client is closed")

            if json is not None and data is not None:
                raise APIRequestError("Provide JSON or form data, not both")

            request_timeout = self.timeout if timeout is None else timeout

            if type(request_timeout) is not int or request_timeout <= 0:
                raise APIRequestError("Invalid request timeout")

            self.logger.info("Executing %s request", method)

            response = self.session.request(
                method=method,
                url=self._build_url(endpoint),
                params=params,
                headers=headers,
                json=json,
                data=data,
                timeout=request_timeout,
                allow_redirects=False,
            )

            self.logger.info(
                "Status: %s | Duration: %.3f seconds", response.status_code, response.elapsed.total_seconds()
            )

            return response

    # ==========================================
    # HTTP METHODS
    # ==========================================

    def get(self, endpoint: str, **kwargs) -> Response:
        return self._request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs) -> Response:
        return self._request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs) -> Response:
        return self._request("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs) -> Response:
        return self._request("PATCH", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> Response:
        return self._request("DELETE", endpoint, **kwargs)

    def head(self, endpoint: str, **kwargs) -> Response:
        return self._request("HEAD", endpoint, **kwargs)

    def options(self, endpoint: str, **kwargs) -> Response:
        return self._request("OPTIONS", endpoint, **kwargs)

    # ==========================================
    # AUTHENTICATION
    # ==========================================

    def _validate_authentication(self, *values):
        if self._closed:
            raise APIAuthenticationError("API client is closed")

        if urlsplit(self.base_url).scheme != "https" or not self.verify_ssl:
            raise APIAuthenticationError("Authentication requires verified HTTPS")

        for value in values:
            if not isinstance(value, str) or not value.strip() or "\r" in value or "\n" in value:
                raise APIAuthenticationError("Invalid authentication value")

    def set_bearer_token(self, token: str):
        self._validate_authentication(token)
        self.clear_authentication()

        self.session.headers["Authorization"] = f"Bearer {token}"
        self._auth_header = "Authorization"

        self.logger.info("Bearer authentication configured")

    def set_basic_auth(self, username: str, password: str):
        self._validate_authentication(username, password)
        self.clear_authentication()

        self.session.auth = (username, password)

        self.logger.info("Basic authentication configured")

    def set_api_key(self, name: str, value: str):
        self._validate_authentication(name, value)

        if name.lower() in {"host", "content-length", "transfer-encoding", "cookie"}:
            raise APIAuthenticationError("Invalid API key header")

        self.clear_authentication()

        self.session.headers[name] = value
        self._auth_header = name

        self.logger.info("API key authentication configured")

    def clear_authentication(self):
        self.session.auth = None
        self.session.headers.pop("Authorization", None)

        if self._auth_header:
            self.session.headers.pop(self._auth_header, None)

        self._auth_header = None
        self.session.cookies.clear()

        self.logger.info("API authentication cleared")

    # ==========================================
    # SESSION MANAGEMENT
    # ==========================================

    def close(self):
        if not self._closed:
            self.session.close()
            self._closed = True

            self.logger.info("API client closed")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False
