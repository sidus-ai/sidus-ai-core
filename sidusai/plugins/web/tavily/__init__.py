import sidusai as sai

import sidusai.core.plugin as _cp
import sidusai.plugins.web.tavily.components as components
import sidusai.plugins.web.tavily.skills as skills

__default_agent_name__ = 'tavily_agent'


from typing import Optional


class TavilySearchPlugin(sai.AgentPlugin):
    """
    Plugin that provides Tavily web search capability.
    """

    def __init__(self, api_key: str, api_url: Optional[str] = None, max_results: Optional[int] = None,
                 search_depth: Optional[str] = None, include_answer: bool = True,
                 include_images: bool = False, include_raw_content: bool = False):
        super().__init__()
        self.api_key = api_key
        self.api_url = api_url if api_url is not None else components.__default_api_url__
        self.max_results = max_results if max_results is not None else components.__default_max_results__
        self.search_depth = search_depth if search_depth is not None else components.__default_search_depth__
        self.include_answer = include_answer
        self.include_images = include_images
        self.include_raw_content = include_raw_content

    def apply_plugin(self, agent: sai.Agent):
        agent.add_component_builder(self._build_client)
        agent.add_skill(skills.tavily_search_skill)
        agent.add_skill(skills.tavily_map_skill)
        agent.add_skill(skills.tavily_crawl_skill)

    def _build_client(self) -> components.TavilyClientComponent:
        return components.TavilyClientComponent(
            api_key=self.api_key,
            api_url=self.api_url,
            max_results=self.max_results,
            search_depth=self.search_depth,
            include_answer=self.include_answer,
            include_images=self.include_images,
            include_raw_content=self.include_raw_content
        )


class TavilySearchTask(sai.CompletedAgentTask):
    """
    Task wrapper for Tavily search.
    """
    pass


class TavilyMapTask(sai.CompletedAgentTask):
    """
    Task wrapper for Tavily map.
    """
    pass


class TavilyCrawlTask(sai.CompletedAgentTask):
    """
    Task wrapper for Tavily crawl.
    """
    pass


class TavilySearchAgent(sai.Agent):
    """
    Agent that performs Tavily search, map, and crawl operations.
    """

    def __init__(self, api_key: str, api_url: Optional[str] = None, max_results: Optional[int] = None,
                 search_depth: Optional[str] = None, include_answer: bool = True,
                 include_images: bool = False, include_raw_content: bool = False):
        super().__init__(__default_agent_name__)

        plugin = TavilySearchPlugin(
            api_key=api_key,
            api_url=api_url,
            max_results=max_results,
            search_depth=search_depth,
            include_answer=include_answer,
            include_images=include_images,
            include_raw_content=include_raw_content
        )
        plugin.apply_plugin(self)

        search_skill_names = _cp.build_and_register_task_skill_names([skills.tavily_search_skill], self)
        map_skill_names = _cp.build_and_register_task_skill_names([skills.tavily_map_skill], self)
        crawl_skill_names = _cp.build_and_register_task_skill_names([skills.tavily_crawl_skill], self)

        self.task_registration(TavilySearchTask, skill_names=search_skill_names)
        self.task_registration(TavilyMapTask, skill_names=map_skill_names)
        self.task_registration(TavilyCrawlTask, skill_names=crawl_skill_names)

    def search(self, query: str, handler):
        if query is None or len(query.strip()) == 0:
            raise ValueError('Query can not be empty')

        value = components.TavilySearchValue(query=query)
        task = TavilySearchTask(self).data(value).then(handler)
        self.task_execute(task)

    def map(self, query: str, handler):
        if query is None or len(query.strip()) == 0:
            raise ValueError('Query can not be empty')

        value = components.TavilyMapValue(query=query)
        task = TavilyMapTask(self).data(value).then(handler)
        self.task_execute(task)

    def crawl(self, url: str, handler):
        if url is None or len(url.strip()) == 0:
            raise ValueError('Url can not be empty')

        value = components.TavilyCrawlValue(url=url)
        task = TavilyCrawlTask(self).data(value).then(handler)
        self.task_execute(task)
