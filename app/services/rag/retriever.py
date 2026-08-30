from app.services.rag.base import BaseService
from app.services.rag.embedder import Embedder

class Retriever(BaseService):

    def __init__(self):

        super().__init__()

        self.embedder = Embedder()

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:

        try:

            query_vector = self.embedder.embed([query])[0]

            search_result = self.client.query_points(
                collection_name=self.collection_name,
                query=query_vector,
                limit=top_k
            )

            return [
                {
                    "id": point.id,
                    "score": point.score,
                    "content": point.payload.get("content"),
                    "metadata": point.payload.get("metadata")
                }
                for point in search_result.points
            ]

        except Exception as e:
            raise RuntimeError(
                f"Failed to retrieve data from Qdrant collection '{self.collection_name}'."
            ) from e