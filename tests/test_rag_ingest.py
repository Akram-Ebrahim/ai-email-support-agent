from app.services.rag.loader import Loader
from app.services.rag.chunker import Chunker
from app.services.rag.embedder import Embedder
from app.services.rag.vector_store import VectorStore
from app.services.rag.retriever import Retriever

# RAG Loader
loader = Loader()
documents = loader.load()

print(f"Loaded {len(documents)} documents from {loader.directory}\n")
print("Sample document content:")
print(documents[0].page_content if documents[0].page_content else "No content available")

# RAG Chunker
chunker = Chunker()
all_chunks = [
    chunk
    for document in documents
    for chunk in chunker.chunk(document)
]

print(f"Chunked {len(all_chunks)} chunks from the documents\n")

for i, chunk in enumerate(all_chunks):
    print(f"Chunk {i + 1}:")
    print(f"Metadata: {chunk.metadata or 'No metadata available'}")
    print(f"Content: {chunk.page_content or 'No content available'}\n")


# RAG Embedder
embedder = Embedder()
embeddings = embedder.embed(
    [
        chunk.page_content 
        for chunk in all_chunks
    ]
)

print(f"Generated embeddings for {len(embeddings)} chunks\n")

# Vector Store (Compose up Qdrant service before running this code)
vector_store = VectorStore()
vector_store.upsert(all_chunks, embeddings)

print(f"Added {len(all_chunks)} chunks to the vector store collection")
print(f"Visit the Qdrant dashboard at http://localhost:6333/dashboard to view the collection and its contents.")