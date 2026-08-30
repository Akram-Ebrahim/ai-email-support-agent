from app.services.rag.retriever import Retriever

# RAG Retriever
query = "How long does a refund take?"

retriever = Retriever()
retrieved_chunks = retriever.retrieve(query, top_k=5)

print(f"Retrieved {len(retrieved_chunks)} chunks for the query: '{query}'\n")

print("Retrieved chunks:")
for chunk in retrieved_chunks:
    print(f"ID: {chunk['id']}")
    print(f"Score: {chunk['score']}")
    print(f"Content: {chunk['content'] or 'No content available'}")
    print(f"Metadata: {chunk['metadata'] or 'No metadata available'}\n")