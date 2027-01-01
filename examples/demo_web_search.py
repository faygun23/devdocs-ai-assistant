"""
Web Search test
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.context_sources.web_search import WebSearchRetriever


def print_result(result: dict, index: int):
    """Sonucu yazdır"""
    print(f"\n{'─' * 60}")
    print(f"🌐 Result {index + 1}")
    print(f"{'─' * 60}")
    print(f"Title: {result['title']}")
    print(f"Source: {result['source']}")
    print(f"URL: {result['url']}")
    print("\nSnippet:")
    print(
        result["snippet"][:200] + "..."
        if len(result["snippet"]) > 200
        else result["snippet"]
    )


def main():
    print("\n" + "=" * 60)
    print("🧪 WEB SEARCH TEST")
    print("=" * 60)

    searcher = WebSearchRetriever(max_results=3)

    # Test 1: Simple search
    print("\n" + "=" * 60)
    print("TEST 1: Simple web search")
    print("=" * 60)

    results = searcher.search("React hooks tutorial 2024")

    for i, result in enumerate(results):
        print_result(result, i)

    # Test 2: Programming docs search
    print("\n" + "=" * 60)
    print("TEST 2: Programming documentation search")
    print("=" * 60)

    results = searcher.search_programming_docs("Python", "async await tutorial")

    for i, result in enumerate(results):
        print_result(result, i)

    # Test 3: Recent search
    print("\n" + "=" * 60)
    print("TEST 3: Recent content search")
    print("=" * 60)

    results = searcher.search_recent("AI code assistant tools")

    for i, result in enumerate(results):
        print_result(result, i)

    print("\n" + "=" * 60)
    print("✅ Demo finished.")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
