
import faiss
import numpy as np


class VectorStore:
    """
    FAISS-based vector database for annual report chunks.
    Uses cosine similarity through normalized embeddings.
    """

    def __init__(self, dimension=384):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.documents = []

    def add_chunks(self, chunks):
        """
        Add embedded chunks to the FAISS index.
        """

        if not chunks:
            return 0

        vectors = np.asarray(
            [chunk["embedding"] for chunk in chunks],
            dtype=np.float32
        )

        if vectors.ndim != 2:
            raise ValueError("Embeddings must be a 2D array.")

        if vectors.shape[1] != self.dimension:
            raise ValueError(
                f"Expected {self.dimension} dimensions, "
                f"received {vectors.shape[1]}."
            )

        if not np.isfinite(vectors).all():
            raise ValueError("Embeddings contain invalid values.")

        vectors = np.ascontiguousarray(vectors)

        faiss.normalize_L2(vectors)

        metadata = [
            {
                key: value
                for key, value in chunk.items()
                if key != "embedding"
            }
            for chunk in chunks
        ]

        self.index.add(vectors)
        self.documents.extend(metadata)

        return len(chunks)

    def search(self, query_embedding, top_k=5):
        """
        Retrieve the most relevant document chunks.
        """

        if self.index.ntotal == 0:
            return []

        if top_k <= 0:
            return []

        query_vector = np.asarray(
            query_embedding,
            dtype=np.float32
        )

        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)

        if query_vector.shape != (1, self.dimension):
            raise ValueError("Invalid query embedding dimensions.")

        if not np.isfinite(query_vector).all():
            raise ValueError("Query embedding contains invalid values.")

        query_vector = np.ascontiguousarray(query_vector)

        faiss.normalize_L2(query_vector)

        k = min(top_k, self.index.ntotal)

        scores, indices = self.index.search(
            query_vector,
            k
        )

        results = []

        for score, index_id in zip(
            scores[0],
            indices[0]
        ):

            if index_id < 0:
                continue

            result = self.documents[int(index_id)].copy()

            result["similarity_score"] = float(score)

            results.append(result)

        return results

    def total_documents(self):
        """Return total indexed chunks."""

        return self.index.ntotal

    def clear(self):
        """Reset the vector database."""

        self.index.reset()
        self.documents = []
      
