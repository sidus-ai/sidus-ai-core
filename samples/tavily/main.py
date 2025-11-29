import os
import sidusai.plugins.web.tavily as tv

def print_results(value: tv.components.TavilySearchValue):
    print(f'Status: {value.status_code}')
    print(f'Answer: {value.answer}')
    top = value.top_result()
    if top is not None:
        print('Top result:')
        print(f"  Title: {top.get('title')}")
        print(f"  URL:   {top.get('url')}")
        print(f"  Snippet: {top.get('content')}")
    else:
        print('No results returned.')

def main():
    api_key = os.environ.get('TAVILY_API_KEY')
    if api_key is None:
        raise EnvironmentError('Please set TAVILY_API_KEY environment variable.')

    agent = tv.TavilySearchAgent(
        api_key=api_key,
        max_results=3,
        include_answer=True,
        include_images=False,
        search_depth='basic'
    )

    agent.application_build()
    agent.search('What is SIDUS AI?', print_results)


if __name__ == '__main__':
    main()
