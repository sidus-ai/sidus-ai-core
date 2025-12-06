from sidusai.plugins.http.values import HttpRequestValue, HttpResponseValue
from sidusai.plugins.http.components import HttpClientComponent


def http_request_skill(value: HttpRequestValue, client: HttpClientComponent) -> HttpResponseValue:
    """
    Generic HTTP request skill that executes any HTTP method.
    
    :param value: HttpRequestValue containing request configuration
    :param client: HttpClientComponent for executing the request
    :return: HttpResponseValue containing response data
    """
    return client.request(value)


def http_get_skill(value: HttpRequestValue, client: HttpClientComponent) -> HttpResponseValue:
    """
    HTTP GET request skill.
    
    :param value: HttpRequestValue containing request configuration
    :param client: HttpClientComponent for executing the request
    :return: HttpResponseValue containing response data
    """
    value.method = 'GET'
    return client.request(value)


def http_post_skill(value: HttpRequestValue, client: HttpClientComponent) -> HttpResponseValue:
    """
    HTTP POST request skill.
    
    :param value: HttpRequestValue containing request configuration
    :param client: HttpClientComponent for executing the request
    :return: HttpResponseValue containing response data
    """
    value.method = 'POST'
    return client.request(value)


def http_put_skill(value: HttpRequestValue, client: HttpClientComponent) -> HttpResponseValue:
    """
    HTTP PUT request skill.
    
    :param value: HttpRequestValue containing request configuration
    :param client: HttpClientComponent for executing the request
    :return: HttpResponseValue containing response data
    """
    value.method = 'PUT'
    return client.request(value)


def http_delete_skill(value: HttpRequestValue, client: HttpClientComponent) -> HttpResponseValue:
    """
    HTTP DELETE request skill.
    
    :param value: HttpRequestValue containing request configuration
    :param client: HttpClientComponent for executing the request
    :return: HttpResponseValue containing response data
    """
    value.method = 'DELETE'
    return client.request(value)


def http_patch_skill(value: HttpRequestValue, client: HttpClientComponent) -> HttpResponseValue:
    """
    HTTP PATCH request skill.
    
    :param value: HttpRequestValue containing request configuration
    :param client: HttpClientComponent for executing the request
    :return: HttpResponseValue containing response data
    """
    value.method = 'PATCH'
    return client.request(value)
