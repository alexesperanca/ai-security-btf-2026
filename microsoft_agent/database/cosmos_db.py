import os
from typing import Optional, List, Dict, Any
from azure.cosmos import CosmosClient, PartitionKey
from azure.cosmos.exceptions import CosmosResourceExistsError, CosmosResourceNotFoundError


class CosmosDBManager:
    """Azure Cosmos DB Manager"""

    def __init__(
        self,
        endpoint: str = os.getenv("COSMOS_ENDPOINT", "https://localhost:8081"),
        key: str = os.getenv("COSMOS_KEY", "C2y6yDjf5/R+ob0N8A7Cgv30VRDJIWEHLM+4QDU5DE2nQ9nDuVTqA3EjrAebzfAUCqWo0OrdA7F3Fu+xWtQ6+Q=="),
        database_name: str = "ai-security-db",
        container_name: str = "items"
    ):
        self.endpoint = endpoint
        self.key = key
        self.database_name = database_name
        self.container_name = container_name
        self.client: Optional[CosmosClient] = None
        self.container = None
        self.initialize()

    def initialize(self):
        """Initialize Cosmos DB connection"""
        self.client = CosmosClient(self.endpoint, self.key)
        self._ensure_database()
        self._ensure_container()

    def _ensure_database(self):
        """Create database if not exists"""
        try:
            self.database = self.client.create_database(id=self.database_name)
        except CosmosResourceExistsError:
            self.database = self.client.get_database_client(self.database_name)

    def _ensure_container(self):
        """Create container if not exists"""
        try:
            self.container = self.database.create_container(
                id=self.container_name,
                partition_key=PartitionKey(path="/id")
            )
        except CosmosResourceExistsError:
            self.container = self.database.get_container_client(self.container_name)

    def insert_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Insert a new item"""
        return self.container.create_item(body=item)

    def get_items(self) -> List[Dict[str, Any]]:
        """Retrieve all items"""
        query = "SELECT * FROM c"
        return list(self.container.query_items(query=query))

    def get_item(self, item_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a single item by ID"""
        try:
            return self.container.read_item(item=item_id, partition_key=item_id)
        except CosmosResourceNotFoundError:
            return None

    def update_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Update an item"""
        return self.container.upsert_item(body=item)

    def delete_item(self, item_id: str):
        """Delete an item"""
        self.container.delete_item(item=item_id, partition_key=item_id)

    def close(self):
        """Close connection"""
        if self.client:
            self.client.close()


# Global Cosmos DB instance
try:
    cosmos_db = CosmosDBManager()
except Exception as e:
    print(f"Warning: Could not initialize Cosmos DB: {e}")
    print("Running in mock mode - install azure-cosmos SDK for production use")
    cosmos_db = None
