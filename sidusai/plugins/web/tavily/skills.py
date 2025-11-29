from sidusai.plugins.web.tavily.components import TavilyClientComponent, TavilySearchValue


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
