"""
Vector Database Retriever - ChromaDB ile semantic search
"""

from typing import Dict, List, Optional

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

from src.config import COLLECTION_NAME, EMBEDDING_MODEL


class VectorDBRetriever:
    """
    ChromaDB kullanarak semantic search yapar
    """

    def __init__(
        self,
        db_path: str,
        collection_name: str = COLLECTION_NAME,
        embedding_model: str = EMBEDDING_MODEL,
    ):
        self.db_path = db_path
        self.collection_name = collection_name
        self.embedding_model_name = embedding_model

        # Embedding model yükle
        print(f"📥 Loading embedding model: {embedding_model}")
        self.embedding_model = SentenceTransformer(embedding_model)
        print("✅ Model loaded!")

        # ChromaDB client
        self.client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False, allow_reset=True),
        )

        # Collection (boş başlatıyoruz, sonra doldurucaz)
        self.collection = None
        self.is_initialized = False

    def create_or_get_collection(self):
        """Collection oluştur veya var olanı getir"""
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "DevDocs documentation embeddings"},
        )
        self.is_initialized = True

    def add_documents(self, chunks: List[Dict], batch_size: int = 100):
        """
        Döküman chunk'larını vector DB'ye ekle

        Args:
            chunks: FileSystemRetriever'dan gelen chunk'lar
                    [{"text": "...", "source": "file.md", "chunk_id": 0}, ...]
        """
        if self.collection is None:
            self.create_or_get_collection()

        print(f"\n{'=' * 60}")
        print("📤 ADDING DOCUMENTS TO VECTOR DB")
        print(f"{'=' * 60}")
        print(f"Total chunks to add: {len(chunks)}")

        # Prepare data
        texts = []
        metadatas = []
        ids = []

        for chunk in chunks:
            # Text
            texts.append(chunk["text"])

            # Metadata
            metadatas.append(
                {
                    "source": chunk["source"],
                    "chunk_id": str(chunk["chunk_id"]),
                    "tokens": str(chunk["tokens"]),
                }
            )

            # Unique ID (source + chunk_id)
            doc_id = f"{chunk['source']}_chunk_{chunk['chunk_id']}"
            ids.append(doc_id)

        # Embeddings oluştur (batch processing ile)
        print("\n🔢 Creating embeddings...")
        all_embeddings = []

        for i in tqdm(range(0, len(texts), batch_size), desc="Embedding batches"):
            batch_texts = texts[i : i + batch_size]
            batch_embeddings = self.embedding_model.encode(
                batch_texts, show_progress_bar=False
            )
            all_embeddings.extend(batch_embeddings.tolist())

        # ChromaDB'ye ekle
        print("\n💾 Adding to ChromaDB...")
        self.collection.add(
            documents=texts, embeddings=all_embeddings, metadatas=metadatas, ids=ids
        )

        print(f"\n✅ Successfully added {len(chunks)} documents!")
        print(f"{'=' * 60}\n")

        self.is_initialized = True

    def search(
        self, query: str, top_k: int = 5, filter_source: Optional[str] = None
    ) -> List[Dict]:
        """
        Semantic search yap

        Args:
            query: "How to prevent infinite useEffect loops?"
            top_k: Kaç sonuç döndür
            filter_source: Opsiyonel, belirli dosyadan ara

        Returns:
            [
                {
                    "text": "chunk content",
                    "source": "react_basics.md",
                    "chunk_id": "0",
                    "distance": 0.234,  # düşük = daha alakalı
                    "similarity": 0.810  # yüksek = daha alakalı
                },
                ...
            ]
        """
        if self.collection is None:
            raise RuntimeError(
                "Collection not initialized. Call create_or_get_collection() first."
            )

        top_k = min(self.collection.count(), top_k)
        if top_k < 1:
            return []
        # Query embedding
        query_embedding = self.embedding_model.encode([query])[0].tolist()

        # Filter oluştur (eğer varsa)
        where_filter = None
        if filter_source:
            where_filter = {"source": filter_source}

        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding], n_results=top_k, where=where_filter
        )

        # Format results
        formatted_results = []

        for i in range(len(results["ids"][0])):
            # Preserve the original ranking score. Chroma uses squared L2 here.
            distance = results["distances"][0][i]
            similarity = 1 / (1 + distance)  # 0-1 arası normalize

            formatted_results.append(
                {
                    "text": results["documents"][0][i],
                    "source": results["metadatas"][0][i]["source"],
                    "chunk_id": results["metadatas"][0][i]["chunk_id"],
                    "tokens": results["metadatas"][0][i]["tokens"],
                    "distance": distance,
                    "similarity": similarity,
                    "query": query,
                }
            )

        return formatted_results

    def reset_collection(self):
        """Collection'ı sıfırla (yeniden başlatmak için)"""
        if self.collection is not None:
            self.client.delete_collection(self.collection_name)
            print(f"🗑️ Deleted collection '{self.collection_name}'")
            self.collection = None
            self.is_initialized = False

    def get_stats(self) -> Dict:
        """Vector DB istatistikleri"""
        if self.collection is None:
            return {"error": "Collection not initialized"}

        return {
            "collection_name": self.collection_name,
            "total_documents": self.collection.count(),
            "embedding_model": self.embedding_model_name,
            "embedding_dimensions": self.embedding_model.get_sentence_embedding_dimension(),
        }
