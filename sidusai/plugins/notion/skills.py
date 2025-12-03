from sidusai.plugins.notion.client import NotionClient

class NotionSkills:
    def __init__(self, client: NotionClient):
        self.client = client

    def search_notion(self, query: str) -> str:
        """
        Search Notion for pages or databases matching the query.
        :param query: The text to search for.
        :return: A JSON string summary of search results.
        """
        results = self.client.search(query=query)
        summary = []
        for item in results.get("results", []):
            obj_type = item.get("object")
            title = "Untitled"
            if obj_type == "page":
                props = item.get("properties", {})
                # Try to find title in properties
                for key, val in props.items():
                    if val.get("type") == "title":
                        title_text = val.get("title", [])
                        if title_text:
                            title = title_text[0].get("plain_text", "")
                        break
            elif obj_type == "database":
                title_text = item.get("title", [])
                if title_text:
                    title = title_text[0].get("plain_text", "")
            
            summary.append(f"{obj_type.capitalize()}: {title} (ID: {item['id']})")
        return "\n".join(summary) if summary else "No results found."

    def read_page(self, page_id: str) -> str:
        """
        Read the content of a Notion page.
        :param page_id: The ID of the page to read.
        :return: The text content of the page.
        """
        blocks = self.client.get_block_children(page_id)
        content = []
        for block in blocks.get("results", []):
            b_type = block.get("type")
            if b_type == "paragraph":
                text = block.get("paragraph", {}).get("rich_text", [])
                if text:
                    content.append(text[0].get("plain_text", ""))
            elif b_type in ["heading_1", "heading_2", "heading_3"]:
                text = block.get(b_type, {}).get("rich_text", [])
                if text:
                    content.append(f"# {text[0].get('plain_text', '')}")
            elif b_type == "bulleted_list_item":
                text = block.get("bulleted_list_item", {}).get("rich_text", [])
                if text:
                    content.append(f"- {text[0].get('plain_text', '')}")
            elif b_type == "numbered_list_item":
                text = block.get("numbered_list_item", {}).get("rich_text", [])
                if text:
                    content.append(f"1. {text[0].get('plain_text', '')}")
            # Add more block types as needed
            
        return "\n".join(content) if content else "Empty page or unsupported block types."

    def query_database(self, database_id: str) -> str:
        """
        Query a Notion database and return its entries.
        :param database_id: The ID of the database.
        :return: A summary of database entries.
        """
        results = self.client.query_database(database_id)
        summary = []
        for page in results.get("results", []):
            props = page.get("properties", {})
            title = "Untitled"
            for key, val in props.items():
                if val.get("type") == "title":
                    title_text = val.get("title", [])
                    if title_text:
                        title = title_text[0].get("plain_text", "")
                    break
            summary.append(f"Page: {title} (ID: {page['id']})")
        return "\n".join(summary) if summary else "No entries found."
