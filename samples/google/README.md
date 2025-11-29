# Google AI Sample

This sample shows how to run a single chat turn using the Google AI (Gemini) plugin.

## Prerequisites

- Python 3.10+
- Install repo deps: `pip install -r requirements.txt`
- Environment:
  - `GOOGLE_API_KEY` – your Google AI API key

## Run

```bash
export GOOGLE_API_KEY="<your google api key>"
export PYTHONPATH="."
python samples/google/main.py
```

The script will build the agent, send one prompt, and print the assistant reply.
