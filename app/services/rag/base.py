from app.core.config import get_settings
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

class BaseService:

    def __init__(self):

        # app settings
        self.settings = get_settings()

        # vector store
        try:
            self.collection_name = self.settings.VECTOR_STORE_COLLECTION_NAME

            self.client = QdrantClient(
                host=self.settings.QDRANT_HOST,
                port=self.settings.QDRANT_PORT
            )

            # Create a collection if it doesn't exist
            if not self.client.collection_exists(self.collection_name):

                self.client.recreate_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.settings.EMBEDDING_MODEL_SIZE,
                        distance=Distance(self.settings.EMBEDDING_MODEL_DISTANCE_METRIC.value)
                    )
                )
        except Exception as e:
            raise RuntimeError(
                f"Failed to connect to Qdrant "
                f"at {self.settings.QDRANT_HOST}:{self.settings.QDRANT_PORT}. "
            ) from e
