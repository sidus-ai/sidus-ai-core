# Notion Plugin Sample

This sample demonstrates how to use the SidusAI Notion Plugin to enable an agent to interact with your Notion workspace.

## Prerequisites

1.  **Notion Integration**:
    *   Go to [My Integrations](https://www.notion.so/my-integrations) in Notion.
    *   Create a new integration.
    *   Copy the "Internal Integration Secret" (API Key).
    *   **Important**: You must share specific pages or databases with your integration for the API to access them. Open a page in Notion, click "..." (top right), go to "Connections", and add your integration.

2.  **DeepSeek API Key**:
    *   This sample uses DeepSeek as the LLM backend. You need a valid API key.

3.  **Python Dependencies**:
    *   Ensure `notion-client` is installed:
        ```bash
        pip install notion-client
        ```

## Setup

Set the following environment variables:

```bash
export NOTION_API_KEY="your_notion_integration_secret"
export DEEPSEEK_API_KEY="your_deepseek_api_key"
```

(On Windows PowerShell):
```powershell
$env:NOTION_API_KEY="your_notion_integration_secret"
$env:DEEPSEEK_API_KEY="your_deepseek_api_key"
```

## Running the Sample

Run the `main.py` script:

```bash
python samples/notion/main.py
```

## What it does

1.  Initializes a `DeepSeekSingleChatAgent`.
2.  Loads the `NotionPlugin`, which registers tools for searching and reading Notion pages.
3.  Sends a query to the agent: "Search for a page about 'Meeting Notes' in Notion and tell me what it says."
4.  The agent uses the `search_notion` tool to find the page.
5.  The agent uses the `read_page` tool to get the content.
6.  The agent summarizes the content back to you.
