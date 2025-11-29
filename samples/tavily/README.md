# Tavily Search Sample

This sample uses the Tavily plugin to run a web search and print the answer plus the top result.

## Prerequisites

- Python 3.10+
- Dependencies from the repo root: `pip install -r requirements.txt`
- Tavily API key in `TAVILY_API_KEY`

## How to run

```bash
export TAVILY_API_KEY="<your tavily api key>"
export PYTHONPATH="."
python samples/tavily/main.py
```

On success you’ll see the HTTP status, the Tavily answer (if returned), and the first result with its title/URL/snippet.
