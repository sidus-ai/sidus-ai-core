import sidusai as sai

__required_modules__ = ['requests']
sai.utils.validate_modules(__required_modules__)

import sidusai.core.plugin as _cp
import sidusai.plugins.http.skills as skills
import sidusai.plugins.http.components as components
from sidusai.plugins.http.values import HttpRequestValue, HttpResponseValue

__http_agent_name__ = 'http_agent_name'


class HttpPlugin(sai.AgentPlugin):
    """
    HTTP plugin for the SidusAI framework.
    Provides HTTP request capabilities to agents.
    """

    def __init__(self, base_url: str = None, default_headers: dict = None,
                 timeout: int = 30, verify_ssl: bool = True):
        """
        Initialize HTTP plugin.
        
        :param base_url: Optional base URL for all requests
        :param default_headers: Default headers to include in all requests
        :param timeout: Default timeout in seconds
        :param verify_ssl: Whether to verify SSL certificates
        """
        super().__init__()
        
        self.base_url = base_url
        self.default_headers = default_headers
        self.timeout = timeout
        self.verify_ssl = verify_ssl

    def apply_plugin(self, agent: sai.Agent):
        """
        Apply the HTTP plugin to an agent.
        Registers the HTTP client component and all HTTP skills.
        
        :param agent: The agent to apply the plugin to
        """
        agent.add_component_builder(self._build_http_client)
        
        # Register all HTTP skills
        agent.add_skill(skills.http_request_skill)
        agent.add_skill(skills.http_get_skill)
        agent.add_skill(skills.http_post_skill)
        agent.add_skill(skills.http_put_skill)
        agent.add_skill(skills.http_delete_skill)
        agent.add_skill(skills.http_patch_skill)

    def _build_http_client(self) -> components.HttpClientComponent:
        """
        Build the HTTP client component.
        
        :return: HttpClientComponent instance
        """
        return components.HttpClientComponent(
            base_url=self.base_url,
            default_headers=self.default_headers,
            timeout=self.timeout,
            verify_ssl=self.verify_ssl
        )


class HttpRequestTask(sai.CompletedAgentTask):
    """
    Task class for HTTP requests.
    Extends CompletedAgentTask to provide HTTP request execution.
    """
    pass


class HttpAgent(sai.Agent):
    """
    Convenience agent class pre-configured with HTTP plugin.
    Provides simplified API for making HTTP requests.
    """

    def __init__(self, base_url: str = None, default_headers: dict = None,
                 timeout: int = 30, verify_ssl: bool = True,
                 prepare_task_skills: [] = None):
        """
        Initialize HTTP agent.
        
        :param base_url: Optional base URL for all requests
        :param default_headers: Default headers to include in all requests
        :param timeout: Default timeout in seconds
        :param verify_ssl: Whether to verify SSL certificates
        :param prepare_task_skills: Additional skills to include in task execution
        """
        super().__init__(__http_agent_name__)
        
        # Apply HTTP plugin
        http_plugin = HttpPlugin(
            base_url=base_url,
            default_headers=default_headers,
            timeout=timeout,
            verify_ssl=verify_ssl
        )
        http_plugin.apply_plugin(self)
        
        # Register task with skills
        task_skills = prepare_task_skills if prepare_task_skills is not None else []
        task_skills.append(skills.http_request_skill)
        
        task_skill_names = _cp.build_and_register_task_skill_names(task_skills, self)
        self.task_registration(HttpRequestTask, skill_names=task_skill_names)

    def send_request(self, request: HttpRequestValue, handler):
        """
        Send an HTTP request and handle the response.
        
        :param request: HttpRequestValue containing request configuration
        :param handler: Handler function to process the response
        """
        if request is None:
            raise ValueError('Request cannot be None')
        
        task = HttpRequestTask(self).data(request).then(handler)
        self.task_execute(task)

    def get(self, url: str, handler, params: dict = None, headers: dict = None):
        """
        Convenience method for GET requests.
        
        :param url: Request URL
        :param handler: Handler function to process the response
        :param params: Query parameters
        :param headers: Request headers
        """
        request = HttpRequestValue(url, 'GET')
        if params:
            request.with_params(params)
        if headers:
            request.with_headers(headers)
        self.send_request(request, handler)

    def post(self, url: str, handler, json_data: dict = None, 
             data=None, headers: dict = None):
        """
        Convenience method for POST requests.
        
        :param url: Request URL
        :param handler: Handler function to process the response
        :param json_data: JSON body data
        :param data: Raw body data
        :param headers: Request headers
        """
        request = HttpRequestValue(url, 'POST')
        if json_data is not None:
            request.with_json(json_data)
        elif data is not None:
            request.with_body(data)
        if headers:
            request.with_headers(headers)
        self.send_request(request, handler)

    def put(self, url: str, handler, json_data: dict = None, 
            data=None, headers: dict = None):
        """
        Convenience method for PUT requests.
        
        :param url: Request URL
        :param handler: Handler function to process the response
        :param json_data: JSON body data
        :param data: Raw body data
        :param headers: Request headers
        """
        request = HttpRequestValue(url, 'PUT')
        if json_data is not None:
            request.with_json(json_data)
        elif data is not None:
            request.with_body(data)
        if headers:
            request.with_headers(headers)
        self.send_request(request, handler)

    def delete(self, url: str, handler, headers: dict = None):
        """
        Convenience method for DELETE requests.
        
        :param url: Request URL
        :param handler: Handler function to process the response
        :param headers: Request headers
        """
        request = HttpRequestValue(url, 'DELETE')
        if headers:
            request.with_headers(headers)
        self.send_request(request, handler)

    def patch(self, url: str, handler, json_data: dict = None, 
              data=None, headers: dict = None):
        """
        Convenience method for PATCH requests.
        
        :param url: Request URL
        :param handler: Handler function to process the response
        :param json_data: JSON body data
        :param data: Raw body data
        :param headers: Request headers
        """
        request = HttpRequestValue(url, 'PATCH')
        if json_data is not None:
            request.with_json(json_data)
        elif data is not None:
            request.with_body(data)
        if headers:
            request.with_headers(headers)
        self.send_request(request, handler)
