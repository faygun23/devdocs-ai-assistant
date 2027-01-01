"""
Vector DB test - Semantic search demo
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.config import DOCUMENTS_DIR, VECTOR_DB_DIR
from src.context_sources.file_system import FileSystemRetriever
from src.context_sources.vector_db import VectorDBRetriever


def print_result(result: dict, index: int):
    """Sonucu güzel formatta yazdır"""
    print(f"\n{'─' * 60}")
    print(f"📄 Result {index + 1}")
    print(f"{'─' * 60}")
    print(f"Source: {result['source']}")
    print(
        f"Similarity: {result['similarity']:.3f} (Distance: {result['distance']:.3f})"
    )
    print("\nText Preview:")
    print(result["text"][:250] + "..." if len(result["text"]) > 250 else result["text"])


def main():
    print("\n" + "=" * 60)
    print("🧪 VECTOR DATABASE - SEMANTIC SEARCH TEST")
    print("=" * 60)

    # Step 1: File System'den dökümanları yükle
    print("\n📂 STEP 1: Loading documents from file system...")
    fs_retriever = FileSystemRetriever(DOCUMENTS_DIR)
    fs_retriever.initialize()

    # Step 2: Vector DB oluştur
    print("\n🗄️ STEP 2: Initializing Vector DB...")
    vector_db = VectorDBRetriever(db_path=VECTOR_DB_DIR, collection_name="devdocs_test")

    # Collection oluştur/getir
    vector_db.create_or_get_collection()

    # Eğer boşsa, dökümanları ekle
    if vector_db.collection.count() == 0:
        print("\n📤 Collection empty, adding documents...")
        vector_db.add_documents(fs_retriever.chunks)
    else:
        print(f"\n✅ Collection already has {vector_db.collection.count()} documents")

    # Stats
    stats = vector_db.get_stats()
    print("\n📊 Vector DB Stats:")
    for key, value in stats.items():
        print(f"   {key}: {value}")

    # Test queries
    print("\n" + "=" * 60)
    print("🔍 SEMANTIC SEARCH TESTS")
    print("=" * 60)

    test_queries = [
        "How do I manage state in React components?",
        "What are Python best practices for loops?",
        "How to avoid database query performance issues?",
        "How do I undo my last git commit?",
        "What performance optimizations should I use?",
    ]

    for query in test_queries:
        print(f"\n{'=' * 60}")
        print(f"🔍 Query: '{query}'")
        print(f"{'=' * 60}")

        results = vector_db.search(query, top_k=3)

        if results:
            print(f"✅ Found {len(results)} results")
            for i, result in enumerate(results):
                print_result(result, i)
        else:
            print("❌ No results found")

    print(f"\n{'=' * 60}")
    print("✅ Demo finished.")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
