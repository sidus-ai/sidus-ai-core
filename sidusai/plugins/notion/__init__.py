import os
import sidusai as sai
from sidusai.core.plugin import SampleConnectionPlugin, build_and_register_task_skill_names
from sidusai.core.agent import Agent
from sidusai.plugins.notion.client import NotionClient
from sidusai.plugins.notion.skills import NotionSkills

class NotionPlugin(SampleConnectionPlugin):
    """
    Plugin for interacting with Notion using the official notion-client.
    """
    def __init__(self):
        super().__init__()
        self.client = None
        self.skills = None

    def apply_plugin(self, agent: Agent):
        # Retrieve API key from environment
        api_key = os.environ.get("NOTION_API_KEY")
        if not api_key:
            print("Warning: NOTION_API_KEY not found in environment variables.")
            return

        try:
            self.client = NotionClient(api_key=api_key)
            self.skills = NotionSkills(self.client)

            # Register skills
            skill_methods = [
                self.skills.search_notion,
                self.skills.read_page,
                self.skills.query_database
            ]
            
            build_and_register_task_skill_names(skill_methods, agent)
        except Exception as e:
            print(f"Failed to initialize Notion Plugin: {e}")
