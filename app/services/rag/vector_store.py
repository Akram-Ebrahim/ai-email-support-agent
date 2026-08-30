from qdrant_client.models import PointStruct
from app.services.rag.base import BaseService
from langchain_core.documents.base import Document

class VectorStore(BaseService):

    def __init__(self):

        super().__init__()

    def upsert(self, chunks: list[Document], embeddings: list[list[float]]) -> None:

        points = []

        for index, (document, embedding) in enumerate(zip(chunks, embeddings)):

            points.append(

                PointStruct(
                    id=index,
                    vector=embedding,
                    payload={
                        "content": document.page_content,
                        "metadata": document.metadata
                    }
                )

            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )
        

        