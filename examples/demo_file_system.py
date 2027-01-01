"""
File System Retriever test script
"""

import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.config import DOCUMENTS_DIR
from src.context_sources.file_system import FileSystemRetriever


def print_chunk(chunk: dict, index: int):
    """Chunk'ı güzel formatta yazdır"""
    print(f"\n{'─' * 60}")
    print(f"📄 Result {index + 1}")
    print(f"{'─' * 60}")
    print(f"Source: {chunk['source']}")
    print(f"Chunk ID: {chunk['chunk_id']}")
    print(f"Tokens: {chunk['tokens']}")
    if "score" in chunk:
        print(f"Score: {chunk['score']}")
    print("\nText Preview:")
    print(chunk["text"][:300] + "..." if len(chunk["text"]) > 300 else chunk["text"])


def main():
    print("\n" + "=" * 60)
    print("🧪 FILE SYSTEM RETRIEVER - TEST")
    print("=" * 60)

    # Initialize
    retriever = FileSystemRetriever(DOCUMENTS_DIR)
    retriever.initialize()

    # Stats
    stats = retriever.get_stats()
    print("\n📊 Statistics:")
    for key, value in stats.items():
        if key != "documents":
            print(f"   {key}: {value}")

    # Test 1: List documents
    print(f"\n{'=' * 60}")
    print("TEST 1: List all documents")
    print(f"{'=' * 60}")
    docs = retriever.list_documents()
    for i, doc in enumerate(docs, 1):
        print(f"{i}. {doc}")

    # Test 2: Search specific file
    print(f"\n{'=' * 60}")
    print("TEST 2: Search in specific file")
    print(f"{'=' * 60}")

    if docs:
        test_file = docs[0]  # İlk dosyayı test et
        print(f"Searching in: {test_file}")
        results = retriever.search_by_filename(test_file)
        print(f"Found {len(results)} chunks")

        if results:
            print_chunk(results[0], 0)

    # Test 3: Keyword search
    print(f"\n{'=' * 60}")
    print("TEST 3: Keyword search across all documents")
    print(f"{'=' * 60}")

    test_queries = ["react", "python", "error", "performance"]

    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        results = retriever.search_all(query, top_k=3)
        print(f"Found {len(results)} results")

        for i, chunk in enumerate(results[:2]):  # İlk 2 sonuç
            print_chunk(chunk, i)

    print(f"\n{'=' * 60}")
    print("✅ Demo finished.")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
