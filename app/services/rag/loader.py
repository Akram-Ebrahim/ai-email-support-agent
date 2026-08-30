from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain_core.documents.base import Document
from app.services.rag.base import BaseService

class Loader(BaseService):

    def __init__(self):

        super().__init__()

        self.directory = Path(self.settings.LOADER_DIRECTORY)

    def load(self) -> list[Document]:

        documents = []

        for file_path in self.directory.glob("*.md"):

            loader = TextLoader(file_path, encoding="utf-8")

            documents.extend(loader.load())

        return documents
