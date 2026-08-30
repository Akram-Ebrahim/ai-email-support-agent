from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents.base import Document
from app.services.rag.base import BaseService

class Embedder(BaseService):

    def __init__(self):

        super().__init__()
        
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.settings.EMBEDDING_MODEL_NAME,
            model_kwargs={"device": "cpu"},
        )

    def embed(self, texts: list[str]) -> list[list[float]]:

        return self.embeddings.embed_documents(texts)
        
