# Vercel AI SDK Plugin Sample

This sample demonstrates how to use the SidusAI Vercel AI SDK plugin.

## Prerequisites

1. Install the Vercel AI SDK for Python:
   ```bash
   pip install ai-sdk-python
   ```
   (Note: Verify the correct package name for https://github.com/repomirrorhq/ai-sdk-python)

2. Set your API Key:
   ```bash
   export OPENAI_API_KEY=your_key_here
   ```
   Or set it in your environment content.

## Usage

Run the sample:
```bash
python samples/vercel_ai/main.py
```

## Configuration

You can configure the model using the `VERCEL_AI_MODEL` environment variable.
Example: `anthropic:claude-3-5-sonnet-20240620` (if provider is supported/installed in sdk).
Default is `openai:gpt-4o-mini`.
