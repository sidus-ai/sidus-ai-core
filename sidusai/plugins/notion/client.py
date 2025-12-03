from notion_client import Client

class NotionClient:
    """
    Wrapper for the official Notion API client.
    """
    def __init__(self, api_key: str):
        self.client = Client(auth=api_key)

    def search(self, query: str = None, filter: dict = None, sort: dict = None):
        """
        Search for pages or databases.
        """
        kwargs = {}
        if query:
            kwargs["query"] = query
        if filter:
            kwargs["filter"] = filter
        if sort:
            kwargs["sort"] = sort
        return self.client.search(**kwargs)

    def get_page(self, page_id: str):
        """
        Retrieve a page.
        """
        return self.client.pages.retrieve(page_id=page_id)

    def get_block_children(self, block_id: str, page_size: int = 100):
        """
        Retrieve block children (page content).
        """
        return self.client.blocks.children.list(block_id=block_id, page_size=page_size)

    def query_database(self, database_id: str, filter: dict = None, sorts: list = None):
        """
        Query a database.
        """
        kwargs = {"database_id": database_id}
        if filter:
            kwargs["filter"] = filter
        if sorts:
            kwargs["sorts"] = sorts
        return self.client.databases.query(**kwargs)
