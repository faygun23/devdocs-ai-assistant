"""
DevDocs AI Assistant - Main CLI
"""

import argparse

from src.orchestrator import MCPOrchestrator


def print_header():
    print("\n" + "=" * 60)
    print("🤖 DevDocs AI Assistant")
    print("   Multi-Source Code Documentation Helper")
    print("=" * 60)
    print("\nCommands:")
    print("  • Type your question")
    print("  • 'quit' or 'exit' to stop")
    print("  • 'stats' for statistics")
    print("  • 'help' for examples")
    print("=" * 60 + "\n")


def print_help():
    """Example queries göster"""
    print("\n" + "=" * 60)
    print("📚 EXAMPLE QUERIES")
    print("=" * 60)
    print("\n🔹 React questions:")
    print("   • How to prevent infinite useEffect loops?")
    print("   • What are React hooks best practices?")
    print("   • How to optimize component rendering?")
    print("\n🔹 Python questions:")
    print("   • Python best practices for error handling")
    print("   • How to use async/await in Python?")
    print("\n🔹 Git questions:")
    print("   • How to undo my last commit?")
    print("   • Difference between git merge and rebase")
    print("\n🔹 Simulated web results (fixed examples):")
    print("   • What are the latest React 18 features?")
    print("   • Latest Python 3.12 updates")
    print("\n🔹 Local files:")
    print("   • Show me my React notes")
    print("   • Find my Django documentation")
    print("=" * 60 + "\n")


def print_response(results: dict):
    """Sonuçları user-friendly formatta göster"""

    # Greeting detection
    if results.get("metadata", {}).get("is_greeting", False):
        print(f"\n{'─' * 60}")
        print("👋 Hello! I'm DevDocs AI Assistant.")
        print(f"{'─' * 60}")
        print("\n💡 I help you find information from your code documentation.")
        print("\n📖 I search through:")
        print("   • Your local documents (PDF, DOCX, Markdown)")
        print("   • Semantic understanding (Vector DB)")
        print("   • Simulated web examples")
        print("\n🎯 Try asking technical questions like:")
        print("   • 'How to prevent infinite useEffect loops in React?'")
        print("   • 'Python best practices for error handling'")
        print("   • 'How to undo git commit?'")
        print("\n💬 Type 'help' for more examples!\n")
        return

    # Normal response
    print(f"\n{'─' * 60}")
    print(f"🔍 Query: {results['query']}")
    print(f"{'─' * 60}")

    print(
        f"\n📊 Sources used: {', '.join(results['sources_used']) if results['sources_used'] else 'None'}"
    )
    print(f"📈 Total results: {results['metadata']['total_results']}")

    # Her kaynaktan top 2 sonuç göster
    if results["vector_db_results"]:
        print("\n🗄️ Top matches from Vector DB:")
        for i, r in enumerate(results["vector_db_results"][:2], 1):
            print(f"   {i}. {r['source']} (Score: {r['similarity']:.2f})")

    if results["file_system_results"]:
        print("\n📂 Top matches from File System:")
        for i, r in enumerate(results["file_system_results"][:2], 1):
            print(f"   {i}. {r['source']} (Score: {r['score']})")

    if results["web_search_results"]:
        print("\n🌐 Simulated web results:")
        for i, r in enumerate(results["web_search_results"][:2], 1):
            print(f"   {i}. {r['title'][:50]}... ({r['source']})")

    # Context preview
    if results["combined_context"]:
        print("\n📝 Combined Context:")
        print("─" * 60)
        print(results["combined_context"])
        print("─" * 60)

        print(
            f"📏 Total context: {results['metadata']['context_length']:,} characters\n"
        )
    else:
        print("\n⚠️ No relevant documentation found for this query.\n")

    if results.get("llm_answer"):
        print(f"\n{'=' * 60}")
        print("🤖 AI-GENERATED ANSWER")
        print(f"{'=' * 60}")

        if results.get("llm_success"):
            print(f"Model: {results.get('llm_model', 'Unknown')}")
            if results.get("llm_usage"):
                usage = results["llm_usage"]
                print(
                    f"Tokens: {usage['input_tokens']} in, {usage['output_tokens']} out"
                )
            print(f"\n{results['llm_answer']}\n")
        else:
            print(f"❌ Error: {results.get('llm_error', 'Unknown')}\n")


def main():
    parser = argparse.ArgumentParser(description="Search your local documentation.")
    parser.add_argument("--query", help="Run a single query and exit")
    parser.add_argument("--no-llm", action="store_true", help="Skip Ollama generation")
    parser.add_argument(
        "--no-web", action="store_true", help="Disable simulated web results"
    )
    parser.add_argument(
        "--keyword", help="Run only local phrase search, without a vector model"
    )
    args = parser.parse_args()
    if args.keyword is not None:
        from src.config import DOCUMENTS_DIR
        from src.context_sources.file_system import FileSystemRetriever

        retriever = FileSystemRetriever(DOCUMENTS_DIR)
        retriever.initialize()
        hits = retriever.search_all(args.keyword)
        for i, hit in enumerate(hits, 1):
            print(f"[{i}] {hit['source']} (score {hit['score']})")
            print(hit["text"])
        if not hits:
            print("No matching passages.")
        return
    print_header()

    # Initialize orchestrator
    print("⚙️ Initializing orchestrator...")
    try:
        orchestrator = MCPOrchestrator(use_web_search=not args.no_web)
    except Exception as e:
        raise SystemExit(f"Error initializing: {e}") from e

    print("✅ Ready! Ask me anything about your documents.\n")

    if args.query is not None:
        result = orchestrator.answer_query(
            args.query, generate_llm_answer=not args.no_llm
        )
        print_response(result)
        if result.get("llm_success") is False:
            raise SystemExit(1)
        return

    # Main loop
    while True:
        try:
            # Get user input
            user_input = input("🤔 You: ").strip()

            if not user_input:
                continue

            # Commands
            if user_input.lower() in ["quit", "exit", "q"]:
                print("\n👋 Goodbye!\n")
                break

            if user_input.lower() in ["help", "examples", "?"]:
                print_help()
                continue

            if user_input.lower() == "stats":
                stats = {
                    "file_system": orchestrator.file_system.get_stats(),
                    "vector_db": orchestrator.vector_db.get_stats(),
                }
                print("\n" + "=" * 60)
                print("📊 SYSTEM STATISTICS")
                print("=" * 60)
                print("\n📂 File System:")
                print(f"   • Documents: {stats['file_system']['total_documents']}")
                print(f"   • Chunks: {stats['file_system']['total_chunks']}")
                print(f"   • Total tokens: {stats['file_system']['total_tokens']:,}")
                print("\n🗄️ Vector Database:")
                print(
                    f"   • Indexed documents: {stats['vector_db']['total_documents']}"
                )
                print(f"   • Embedding model: {stats['vector_db']['embedding_model']}")
                print(
                    f"   • Vector dimensions: {stats['vector_db']['embedding_dimensions']}"
                )
                print(
                    f"\n🌐 Web Search: {'Enabled (Mock)' if orchestrator.web_search else 'Disabled'}"
                )
                print("=" * 60 + "\n")
                continue

            # Process query
            print("\n🔄 Processing...")
            results = orchestrator.answer_query(
                user_input,
                auto_select_sources=True,
                top_k_per_source=3,
                generate_llm_answer=not args.no_llm,
            )

            # Show results
            print_response(results)

        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 Interrupted. Goodbye!\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            continue


if __name__ == "__main__":
    main()
