from sidusai.plugins.web.tavily.components import TavilyClientComponent, TavilySearchValue
from sidusai.plugins.web.tavily.components import TavilyMapValue, TavilyCrawlValue


def tavily_search_skill(value: TavilySearchValue, client: TavilyClientComponent) -> TavilySearchValue:
    """
    Perform a Tavily search and enrich the value with results.
    """
    response = client.search(value.query)
    value.status_code = response.status_code
    value.answer = response.answer
    value.results = response.results
    value.raw_response = response.response
    value.images = response.images
    value.response_time = response.response_time
    return value


def tavily_map_skill(value: TavilyMapValue, client: TavilyClientComponent) -> TavilyMapValue:
    """
    Perform a Tavily map call and enrich the value with results.
    """
    response = client.map(value.query)
    value.status_code = response.status_code
    value.map = response.response.get('map') if isinstance(response.response, dict) else None
    value.raw_response = response.response
    return value


def tavily_crawl_skill(value: TavilyCrawlValue, client: TavilyClientComponent) -> TavilyCrawlValue:
    """
    Perform a Tavily crawl call and enrich the value with results.
    """
    response = client.crawl(value.url)
    value.status_code = response.status_code
    if isinstance(response.response, dict):
        value.results = response.response.get('results', [])
    value.raw_response = response.response
    return value
