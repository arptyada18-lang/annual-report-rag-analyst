
import numpy as np
from sentence_transformers import SentenceTransformer


DEFAULT_MODEL = "all-MiniLM-L6-v2"


class EmbeddingEngine:
    """
    Converts document chunks into semantic embeddings.
    """

    def __init__(self, model_name=DEFAULT_MODEL):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

    def generate_embeddings(self, texts):
        """
        Generate normalized embeddings for a list of texts.
        """

        if not texts:
            return np.empty((0, 384), dtype=np.float32)

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return np.asarray(
            embeddings,
            dtype=np.float32
        )

    def embed_chunks(self, chunks):
        """
        Generate embeddings while preserving chunk metadata.
        """

        if not chunks:
            return []

        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        vectors = self.generate_embeddings(texts)

        embedded_chunks = []

        for chunk, vector in zip(chunks, vectors):

            embedded_chunks.append({
                **chunk,
                "embedding": vector
            })

        return embedded_chunks
      
