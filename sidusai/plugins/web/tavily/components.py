import json
import urllib.request
import urllib.error
from typing import Optional, List, Any

from sidusai.core.plugin import AgentValue

__default_api_url__ = 'https://api.tavily.com'
__default_max_results__ = 5
__default_search_depth__ = 'basic'  # allowed: basic | advanced


class TavilyResponse:
    """
    Lightweight wrapper around the Tavily search response.
    """

    def __init__(self, status_code: int, payload: dict):
        self.status_code = status_code
        self.answer = payload.get('answer')
        self.query = payload.get('query')
        self.results = payload.get('results', [])
        self.images = payload.get('images', [])
        self.response_time = payload.get('response_time')
        self.response = payload


class TavilyClientComponent:
    """
    Minimal Tavily HTTP client without external dependencies.
    """

    def __init__(self,
                 api_key: str,
                 api_url: str = __default_api_url__,
                 max_results: int = __default_max_results__,
                 search_depth: str = __default_search_depth__,
                 include_answer: bool = True,
                 include_images: bool = False,
                 include_raw_content: bool = False):
        if api_key is None:
            raise ValueError('api_key can not be None')

        self.api_key = api_key
        self.api_url = api_url.rstrip('/')
        self.max_results = max_results
        self.search_depth = search_depth
        self.include_answer = include_answer
        self.include_images = include_images
        self.include_raw_content = include_raw_content

    def search(self, query: str,
               include_domains: Optional[List[str]] = None,
               exclude_domains: Optional[List[str]] = None,
               **overrides) -> TavilyResponse:
        """
        Perform a Tavily search.
        Extra options are merged into payload to keep parity with the API.
        """
        if query is None or len(query.strip()) == 0:
            raise ValueError('query can not be empty')

        payload = {
            'api_key': self.api_key,
            'query': query,
            'max_results': self.max_results,
            'search_depth': self.search_depth,
            'include_answer': self.include_answer,
            'include_images': self.include_images,
            'include_raw_content': self.include_raw_content
        }

        if include_domains is not None:
            payload['include_domains'] = include_domains
        if exclude_domains is not None:
            payload['exclude_domains'] = exclude_domains

        payload.update(overrides)

        data = self._post('/search', payload)
        return TavilyResponse(data[0], data[1])

    def extract(self, url: str, **overrides) -> TavilyResponse:
        """
        Extract structured content from a single URL.
        """
        payload = {
            'api_key': self.api_key,
            'url': url
        }
        payload.update(overrides)
        status_code, data = self._post('/extract', payload)
        return TavilyResponse(status_code, data)

    def crawl(self, url: str, **overrides) -> TavilyResponse:
        """
        Crawl a URL (and linked pages, depending on Tavily account limits).
        """
        payload = {
            'api_key': self.api_key,
            'url': url
        }
        payload.update(overrides)
        status_code, data = self._post('/crawl', payload)
        return TavilyResponse(status_code, data)

    def map(self, query: str, **overrides) -> TavilyResponse:
        """
        Generate a research map for a query.
        """
        payload = {
            'api_key': self.api_key,
            'query': query
        }
        payload.update(overrides)
        status_code, data = self._post('/map', payload)
        return TavilyResponse(status_code, data)

    def _post(self, path: str, payload: dict) -> tuple[int, dict]:
        body = json.dumps(payload).encode('utf-8')
        request = urllib.request.Request(
            url=f'{self.api_url}{path}',
            data=body,
            method='POST',
            headers={
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
        )

        try:
            with urllib.request.urlopen(request, timeout=10) as resp:
                status_code = resp.getcode()
                content = resp.read().decode('utf-8')
                data = self._safe_json(content)
        except urllib.error.HTTPError as e:
            status_code = e.code
            content = e.read().decode('utf-8') if e.fp is not None else ''
            data = self._safe_json(content) if content else {'error': str(e)}
        except urllib.error.URLError as e:
            raise ConnectionError(f'Tavily request failed: {e}') from e

        return status_code, data

    def _safe_json(self, content: str) -> dict:
        try:
            return json.loads(content) if content else {}
        except json.JSONDecodeError:
            return {'raw': content}


class TavilySearchValue(AgentValue):
    """
    AgentValue wrapper for Tavily search results.
    """

    def __init__(self, query: str):
        super().__init__()
        self.query: str = query
        self.answer: Optional[Any] = None
        self.results: list[Any] = []
        self.status_code: Optional[int] = None
        self.raw_response: Optional[dict[str, Any]] = None
        self.images: list[Any] = []
        self.response_time: Optional[float] = None

    def top_result(self) -> Any | None:
        return self.results[0] if len(self.results) > 0 else None


class TavilyMapValue(AgentValue):
    """
    AgentValue wrapper for Tavily map responses.
    """

    def __init__(self, query: str):
        super().__init__()
        self.query: str = query
        self.map: Optional[Any] = None
        self.status_code: Optional[int] = None
        self.raw_response: Optional[dict[str, Any]] = None


class TavilyCrawlValue(AgentValue):
    """
    AgentValue wrapper for Tavily crawl responses.
    """

    def __init__(self, url: str):
        super().__init__()
        self.url: str = url
        self.results: list[Any] = []
        self.status_code: Optional[int] = None
        self.raw_response: Optional[dict[str, Any]] = None
