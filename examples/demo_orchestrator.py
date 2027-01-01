"""
MCP Orchestrator - Complete integration test
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.orchestrator import MCPOrchestrator


def print_results(results: dict):
    """Sonuçları güzel formatta yazdır"""
    print(f"\n{'=' * 60}")
    print("📊 RESULTS SUMMARY")
    print(f"{'=' * 60}")
    print(f"Query: {results['query']}")
    print(f"Sources used: {', '.join(results['sources_used'])}")
    print(f"Total results: {results['metadata']['total_results']}")
    print(f"Context length: {results['metadata']['context_length']:,} chars")

    # File System
    if results["file_system_results"]:
        print(f"\n📂 File System Results: {len(results['file_system_results'])}")
        for i, r in enumerate(results["file_system_results"][:2], 1):
            print(f"   {i}. {r['source']} (Score: {r['score']})")

    # Vector DB
    if results["vector_db_results"]:
        print(f"\n🗄️ Vector DB Results: {len(results['vector_db_results'])}")
        for i, r in enumerate(results["vector_db_results"][:2], 1):
            print(f"   {i}. {r['source']} (Similarity: {r['similarity']:.3f})")

    # Web Search
    if results["web_search_results"]:
        print(f"\n🌐 Web Search Results: {len(results['web_search_results'])}")
        for i, r in enumerate(results["web_search_results"][:2], 1):
            print(f"   {i}. {r['title'][:50]}...")

    # Combined context preview
    print("\n📝 Combined Context Preview:")
    print(results["combined_context"][:500] + "...\n")


def main():
    print("\n" + "=" * 60)
    print("🧪 MCP ORCHESTRATOR - INTEGRATION TEST")
    print("=" * 60)

    # Initialize orchestrator
    orchestrator = MCPOrchestrator(use_web_search=True)

    # Test queries
    test_queries = [
        {
            "query": "How do I prevent infinite useEffect loops in React?",
            "auto_select": True,
        },
        {
            "query": "What are Python best practices for error handling?",
            "auto_select": True,
        },
        {"query": "How to undo my last git commit?", "auto_select": True},
        {
            "query": "What are the latest React 18 features?",  # Web search trigger
            "auto_select": True,
        },
    ]

    for test in test_queries:
        print(f"\n{'=' * 60}")
        print(f"🔍 TEST QUERY: {test['query']}")
        print(f"{'=' * 60}")

        # Get results
        results = orchestrator.answer_query(
            test["query"], auto_select_sources=test["auto_select"], top_k_per_source=3
        )

        print_results(results)

        # Show prompt
        print(f"\n{'=' * 60}")
        print("📄 GENERATED PROMPT (first 500 chars):")
        print(f"{'=' * 60}")
        print(results["prompt"][:500] + "...\n")

    print("\n" + "=" * 60)
    print("✅ Orchestrator demo finished.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
