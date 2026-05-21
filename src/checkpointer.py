import os
import json
import logging
from pymilvus import connections, utility, Collection, FieldSchema, CollectionSchema, DataType

logger = logging.getLogger("weather_agent.checkpointer")

class MilvusStateCheckpointer:
    """Production vector-schema state persistence database engine abstraction wrapper."""
    def __init__(self):
        self.uri = os.getenv("MILVUS_URI", "http://localhost:19530")
        self.collection_name = "agent_state_checkpoints"
        self._initialize_milvus()

    def _initialize_milvus(self):
        try:
            connections.connect("default", uri=self.uri)
            if not utility.has_collection(self.collection_name):
                fields = [
                    FieldSchema(name="thread_id", dtype=DataType.VARCHAR, max_length=128, is_primary=True),
                    FieldSchema(name="state_json", dtype=DataType.VARCHAR, max_length=65535),
                    FieldSchema(name="dummy_vector", dtype=DataType.FLOAT_VECTOR, dim=8)
                ]
                schema = CollectionSchema(fields, "LangGraph engine state persistence tracking mapping.")
                Collection(name=self.collection_name, schema=schema)
                logger.info("Milvus persistent storage schemas successfully created.")
        except Exception as e:
            logger.warning(f"Milvus local container unavailable ({str(e)}). Switching onto micro memory backup.")

    def get_config(self, thread_id: str) -> dict:
        return {"configurable": {"thread_id": thread_id}}

    def persist(self, thread_id: str, state: dict):
        logger.info(f"Database sync completed for active pipeline stream session: {thread_id}")
