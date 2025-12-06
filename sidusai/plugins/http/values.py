from sidusai.core.types import AgentValue


class HttpRequestValue(AgentValue):
    """
    Agent value wrapper for HTTP request data.
    Provides a builder pattern for constructing HTTP requests.
    """

    def __init__(self, url: str = None, method: str = 'GET'):
        super().__init__()
        self.url = url
        self.method = method.upper()
        self.headers = {}
        self.params = {}
        self.body = None
        self.timeout = 30
        self.json_body = None

    def with_url(self, url: str):
        """Set the request URL"""
        self.url = url
        return self

    def with_method(self, method: str):
        """Set the HTTP method"""
        self.method = method.upper()
        return self

    def with_headers(self, headers: dict):
        """Set request headers"""
        self.headers.update(headers)
        return self

    def with_header(self, key: str, value: str):
        """Add a single header"""
        self.headers[key] = value
        return self

    def with_params(self, params: dict):
        """Set query parameters"""
        self.params.update(params)
        return self

    def with_param(self, key: str, value: str):
        """Add a single query parameter"""
        self.params[key] = value
        return self

    def with_body(self, body: str | bytes):
        """Set raw request body"""
        self.body = body
        return self

    def with_json(self, json_data: dict | list):
        """Set JSON request body"""
        self.json_body = json_data
        return self

    def with_timeout(self, timeout: int):
        """Set request timeout in seconds"""
        self.timeout = timeout
        return self


class HttpResponseValue(AgentValue):
    """
    Agent value wrapper for HTTP response data.
    Contains response status, headers, and body.
    """

    def __init__(self, status_code: int = None, headers: dict = None, 
                 body: str = None, url: str = None, error: Exception = None):
        super().__init__()
        self.status_code = status_code
        self.headers = headers if headers is not None else {}
        self.body = body
        self.url = url
        self.error = error
        self._json_cache = None

    def is_success(self) -> bool:
        """Check if response status is 2xx"""
        return self.status_code is not None and 200 <= self.status_code < 300

    def is_error(self) -> bool:
        """Check if there was an error or status is not 2xx"""
        return self.error is not None or not self.is_success()

    def json(self) -> dict | list | None:
        """Parse response body as JSON"""
        if self._json_cache is not None:
            return self._json_cache

        if self.body is None:
            return None

        try:
            import json
            self._json_cache = json.loads(self.body)
            return self._json_cache
        except (json.JSONDecodeError, ValueError):
            return None

    def text(self) -> str | None:
        """Get response body as text"""
        return self.body

    def get_header(self, key: str, default=None):
        """Get a specific header value"""
        return self.headers.get(key, default)
