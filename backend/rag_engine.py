
from backend.embeddings import EmbeddingEngine
from backend.vector_store import VectorStore


class RAGEngine:
    """
    Retrieval engine for Annual Report Analyst.

    Converts report chunks into embeddings,
    stores them in FAISS and retrieves relevant
    information for user questions.
    """

    def __init__(self, dimension=384):
        self.embedding_engine = EmbeddingEngine()
        self.vector_store = VectorStore(dimension)
        self.is_indexed = False

    def index_chunks(self, chunks):
        """
        Embed and index document chunks.
        """

        if not chunks:
            raise ValueError("No document chunks provided.")

        embedded_chunks = (
            self.embedding_engine.embed_chunks(chunks)
        )

        count = self.vector_store.add_chunks(
            embedded_chunks
        )

        self.is_indexed = count > 0

        return {
            "indexed_chunks": count,
            "total_chunks": self.vector_store.total_documents()
        }

    def retrieve(self, question, top_k=5):
        """
        Retrieve relevant chunks for a question.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not self.is_indexed:
            return []

        query_vector = (
            self.embedding_engine.generate_embeddings(
                [question.strip()]
            )[0]
        )

        results = self.vector_store.search(
            query_vector,
            top_k=top_k
        )

        return results

    def build_context(self, question, top_k=5):
        """
        Build context with original page references.
        """

        results = self.retrieve(
            question,
            top_k=top_k
        )

        if not results:
            return {
                "context": "",
                "sources": [],
                "results_found": 0
            }

        context_parts = []
        sources = []

        for result in results:

            page = result.get("page_number", "Unknown")
            text = result.get("text", "")

            context_parts.append(
                f"[Source: Page {page}]\n{text}"
            )

            sources.append({
                "page_number": page,
                "chunk_id": result.get("chunk_id"),
                "similarity_score": result.get(
                    "similarity_score", 0
                ),
                "text": text
            })

        return {
            "context": "\n\n".join(context_parts),
            "sources": sources,
            "results_found": len(results)
        }

    def clear(self):
        """
        Clear indexed document data.
        """

        self.vector_store.clear()
        self.is_indexed = False
      
