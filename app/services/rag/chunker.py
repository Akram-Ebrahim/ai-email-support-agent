from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_core.documents.base import Document
from app.services.rag.base import BaseService

class Chunker(BaseService):

    def __init__(self):

        super().__init__()

        self.splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=self.settings.CHUNKER_HEADERS_TO_SPLIT,
        )

    def chunk(self, document: Document) -> list[Document]:

        return self.splitter.split_text(document.page_content)