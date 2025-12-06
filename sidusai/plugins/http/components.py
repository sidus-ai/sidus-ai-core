import requests
import json

from sidusai.plugins.http.values import HttpRequestValue, HttpResponseValue


class HttpClientComponent:
    """
    A component class that wraps HTTP client functionality.
    Used for making HTTP requests within the SidusAI framework.
    """

    def __init__(self, base_url: str = None, default_headers: dict = None, 
                 timeout: int = 30, verify_ssl: bool = True):
        """
        Initialize HTTP client component.
        
        :param base_url: Optional base URL to prepend to all requests
        :param default_headers: Default headers to include in all requests
        :param timeout: Default timeout in seconds
        :param verify_ssl: Whether to verify SSL certificates
        """
        self.base_url = base_url
        self.default_headers = default_headers if default_headers is not None else {}
        self.default_timeout = timeout
        self.verify_ssl = verify_ssl

    def request(self, request_value: HttpRequestValue) -> HttpResponseValue:
        """
        Execute an HTTP request based on the provided request value.
        
        :param request_value: HttpRequestValue containing request configuration
        :return: HttpResponseValue containing response data
        """
        try:
            # Build the full URL
            url = self._build_url(request_value.url)
            
            # Merge headers
            headers = {**self.default_headers, **request_value.headers}
            
            # Prepare request parameters
            timeout = request_value.timeout if request_value.timeout else self.default_timeout
            
            # Prepare body
            data = None
            json_data = None
            
            if request_value.json_body is not None:
                json_data = request_value.json_body
                # Ensure Content-Type is set for JSON
                if 'Content-Type' not in headers:
                    headers['Content-Type'] = 'application/json'
            elif request_value.body is not None:
                data = request_value.body
            
            # Make the request
            response = requests.request(
                method=request_value.method,
                url=url,
                headers=headers,
                params=request_value.params,
                data=data,
                json=json_data,
                timeout=timeout,
                verify=self.verify_ssl
            )
            
            # Build response value
            return HttpResponseValue(
                status_code=response.status_code,
                headers=dict(response.headers),
                body=response.text,
                url=response.url
            )
            
        except requests.exceptions.RequestException as e:
            # Handle request errors
            return HttpResponseValue(
                status_code=None,
                headers={},
                body=None,
                url=request_value.url,
                error=e
            )
        except Exception as e:
            # Handle unexpected errors
            return HttpResponseValue(
                status_code=None,
                headers={},
                body=None,
                url=request_value.url,
                error=e
            )

    def _build_url(self, url: str) -> str:
        """
        Build the full URL by combining base_url with the provided URL.
        
        :param url: The URL or path
        :return: Full URL
        """
        if url is None:
            raise ValueError("URL cannot be None")
        
        # If URL is absolute, use it as-is
        if url.startswith('http://') or url.startswith('https://'):
            return url
        
        # If we have a base URL, combine them
        if self.base_url:
            # Remove trailing slash from base_url and leading slash from url
            base = self.base_url.rstrip('/')
            path = url.lstrip('/')
            return f"{base}/{path}"
        
        return url

    def get(self, url: str, params: dict = None, headers: dict = None) -> HttpResponseValue:
        """
        Convenience method for GET requests.
        
        :param url: Request URL
        :param params: Query parameters
        :param headers: Request headers
        :return: HttpResponseValue
        """
        request = HttpRequestValue(url, 'GET')
        if params:
            request.with_params(params)
        if headers:
            request.with_headers(headers)
        return self.request(request)

    def post(self, url: str, json_data: dict = None, data=None, 
             headers: dict = None) -> HttpResponseValue:
        """
        Convenience method for POST requests.
        
        :param url: Request URL
        :param json_data: JSON body data
        :param data: Raw body data
        :param headers: Request headers
        :return: HttpResponseValue
        """
        request = HttpRequestValue(url, 'POST')
        if json_data is not None:
            request.with_json(json_data)
        elif data is not None:
            request.with_body(data)
        if headers:
            request.with_headers(headers)
        return self.request(request)

    def put(self, url: str, json_data: dict = None, data=None, 
            headers: dict = None) -> HttpResponseValue:
        """
        Convenience method for PUT requests.
        
        :param url: Request URL
        :param json_data: JSON body data
        :param data: Raw body data
        :param headers: Request headers
        :return: HttpResponseValue
        """
        request = HttpRequestValue(url, 'PUT')
        if json_data is not None:
            request.with_json(json_data)
        elif data is not None:
            request.with_body(data)
        if headers:
            request.with_headers(headers)
        return self.request(request)

    def delete(self, url: str, headers: dict = None) -> HttpResponseValue:
        """
        Convenience method for DELETE requests.
        
        :param url: Request URL
        :param headers: Request headers
        :return: HttpResponseValue
        """
        request = HttpRequestValue(url, 'DELETE')
        if headers:
            request.with_headers(headers)
        return self.request(request)

    def patch(self, url: str, json_data: dict = None, data=None, 
              headers: dict = None) -> HttpResponseValue:
        """
        Convenience method for PATCH requests.
        
        :param url: Request URL
        :param json_data: JSON body data
        :param data: Raw body data
        :param headers: Request headers
        :return: HttpResponseValue
        """
        request = HttpRequestValue(url, 'PATCH')
        if json_data is not None:
            request.with_json(json_data)
        elif data is not None:
            request.with_body(data)
        if headers:
            request.with_headers(headers)
        return self.request(request)
