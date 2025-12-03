import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from sidusai.plugins.deepseek import DeepSeekSingleChatAgent
from sidusai.plugins.notion import NotionPlugin

def main():
    # Check for API keys
    if not os.environ.get("DEEPSEEK_API_KEY"):
        print("Please set DEEPSEEK_API_KEY environment variable.")
        return
    if not os.environ.get("NOTION_API_KEY"):
        print("Please set NOTION_API_KEY environment variable.")
        return

    # Initialize Agent (using DeepSeek as the brain)
    agent = DeepSeekSingleChatAgent(
        api_key=os.environ.get("DEEPSEEK_API_KEY"),
        system_prompt="You are a helpful assistant that can read Notion pages. Use the provided tools to search and read content."
    )

    # Apply Notion Plugin
    notion_plugin = NotionPlugin()
    notion_plugin.apply_plugin(agent)

    print("Agent initialized with Notion skills.")

    # Define a task handler
    def handle_response(ctx, value):
        print("\n--- Agent Response ---")
        print(value.last_content())
        print("----------------------\n")

    # Example interaction
    user_query = "Search for a page about 'Meeting Notes' in Notion and tell me what it says."
    print(f"User: {user_query}")
    
    agent.send_to_chat(user_query, handle_response)

if __name__ == "__main__":
    main()
