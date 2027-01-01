"""
MCP Orchestrator - 3 context kaynağını koordine eder
"""

import re
from typing import Dict, List

from src.config import DOCUMENTS_DIR, VECTOR_DB_DIR

# Context sources
from src.context_sources.file_system import FileSystemRetriever
from src.context_sources.web_search import WebSearchRetriever
from src.llm_client import build_prompt


class MCPOrchestrator:
    """
    In-process context orchestrator for the MCP course assignment

    3 kaynağı akıllıca kullanır:
    1. File System (local documents)
    2. Vector DB (semantic search)
    3. Web Search (static examples)
    """

    def __init__(
        self,
        docs_path: str = DOCUMENTS_DIR,
        vector_db_path: str = VECTOR_DB_DIR,
        use_web_search: bool = True,
    ):
        from src.context_sources.vector_db import VectorDBRetriever

        print("\n" + "=" * 60)
        print("🚀 MCP ORCHESTRATOR - INITIALIZATION")
        print("=" * 60)

        # Initialize retrievers
        print("\n📂 Initializing File System...")
        self.file_system = FileSystemRetriever(docs_path)
        self.file_system.initialize()

        print("\n🗄️ Initializing Vector DB...")
        self.vector_db = VectorDBRetriever(vector_db_path)
        self.vector_db.create_or_get_collection()

        # Eğer Vector DB boşsa, dökümanları ekle
        if self.vector_db.collection.count() == 0:
            print("📤 Populating Vector DB with documents...")
            self.vector_db.add_documents(self.file_system.chunks)

        if use_web_search:
            print("\n🌐 Initializing Web Search...")
            self.web_search = WebSearchRetriever()
        else:
            self.web_search = None

        print("\n" + "=" * 60)
        print("✅ Orchestrator ready!")
        print("=" * 60 + "\n")

    def query(
        self,
        user_query: str,
        top_k_per_source: int = 3,
        use_file_system: bool = True,
        use_vector_db: bool = True,
        use_web_search: bool = False,
        auto_select_sources: bool = True,
    ) -> Dict:
        """
        Ana query fonksiyonu - tüm kaynakları koordine eder

        Args:
            user_query: "How to prevent infinite useEffect loops?"
            top_k_per_source: Her kaynaktan kaç sonuç
            use_*: Manuel kaynak seçimi
            auto_select_sources: Otomatik kaynak seçimi (önerilen)

        Returns:
            {
                'query': "...",
                'sources_used': ['vector_db', 'web_search'],
                'file_system_results': [...],
                'vector_db_results': [...],
                'web_search_results': [...],
                'combined_context': "...",
                'metadata': {...}
            }
        """
        print(f"\n{'=' * 60}")
        print(f"🔍 QUERY: {user_query}")
        print(f"{'=' * 60}")

        if top_k_per_source < 1:
            raise ValueError("top_k_per_source must be positive")
        # Otomatik kaynak seçimi
        if auto_select_sources:
            sources = self._decide_sources(user_query)

            # GREETING / IRRELEVANT QUERY
            if not sources:
                print("\n💭 This looks like a greeting or non-technical query")
                print("   No documentation search needed.\n")
                return {
                    "query": user_query,
                    "sources_used": [],
                    "file_system_results": [],
                    "vector_db_results": [],
                    "web_search_results": [],
                    "combined_context": "",
                    "metadata": {
                        "total_results": 0,
                        "context_length": 0,
                        "sources_count": 0,
                        "is_greeting": True,
                    },
                }

            use_file_system = "file_system" in sources
            use_vector_db = "vector_db" in sources
            use_web_search = "web_search" in sources

        print("\n📋 Sources to use:")
        print(f"   • File System: {'✅' if use_file_system else '❌'}")
        print(f"   • Vector DB: {'✅' if use_vector_db else '❌'}")
        print(f"   • Web Search: {'✅' if use_web_search else '❌'}")

        # Her kaynaktan sonuç topla
        results = {
            "query": user_query,
            "sources_used": [],
            "file_system_results": [],
            "vector_db_results": [],
            "web_search_results": [],
        }

        # 1. File System Search
        if use_file_system:
            print("\n📂 Searching File System...")
            fs_results = self.file_system.search_all(user_query, top_k=top_k_per_source)
            results["file_system_results"] = fs_results
            results["sources_used"].append("file_system")
            print(f"   Found {len(fs_results)} results")

        # 2. Vector DB Search (Semantic)
        if use_vector_db:
            print("\n🗄️ Searching Vector DB (semantic)...")
            vdb_results = self.vector_db.search(user_query, top_k=top_k_per_source)
            results["vector_db_results"] = vdb_results
            results["sources_used"].append("vector_db")
            print(f"   Found {len(vdb_results)} results")

        # 3. Web Search
        if use_web_search and self.web_search:
            print("\n🌐 Loading simulated web results...")
            web_results = self.web_search.search(
                user_query, max_results=top_k_per_source
            )
            results["web_search_results"] = web_results
            results["sources_used"].append("web_search")
            print(f"   Found {len(web_results)} results")

        # Combine & deduplicate
        print("\n🔗 Combining results...")
        combined_context = self._combine_results(results)
        results["combined_context"] = combined_context

        # Metadata
        results["metadata"] = {
            "total_results": (
                len(results["file_system_results"])
                + len(results["vector_db_results"])
                + len(results["web_search_results"])
            ),
            "context_length": len(combined_context),
            "sources_count": len(results["sources_used"]),
        }

        print(f"   Total results: {results['metadata']['total_results']}")
        print(f"   Context length: {results['metadata']['context_length']} chars")

        return results

    def _decide_sources(self, query: str) -> List[str]:
        """
        Query'ye göre hangi kaynakları kullanacağına karar ver (İYİLEŞTİRİLMİŞ)
        """
        text = " ".join(query.casefold().strip(" !?.,").split())
        greetings = {
            "hi",
            "hello",
            "hey",
            "how are you",
            "what's up",
            "good morning",
            "good evening",
            "good afternoon",
            "merhaba",
            "selam",
            "nasılsın",
        }
        if not text or text in greetings:
            return []
        words = set(re.findall(r"\w+", text))
        local = {
            "my",
            "our",
            "note",
            "notes",
            "document",
            "documents",
            "documentation",
            "file",
            "files",
            "project",
            "readme",
            "guide",
            "tutorial",
            "reference",
            "cheatsheet",
        }
        current = {
            "current",
            "latest",
            "recent",
            "new",
            "güncel",
            "today",
            "now",
            "upcoming",
            "future",
        }
        sources = []
        if words & local or "show me" in text:
            sources.append("file_system")
        sources.append("vector_db")
        if words & current or re.search(r"\b20\d{2}\b", text):
            sources.append("web_search")
        return sources

    def _combine_results(self, results: Dict) -> str:
        """Keep one numbered reference per unique local chunk or demo URL."""
        parts = []
        seen = set()
        for key, source in (
            ("file_system_results", "File System"),
            ("vector_db_results", "Vector DB"),
        ):
            for hit in results[key]:
                identity = (hit["source"], str(hit["chunk_id"]))
                if identity in seen:
                    continue
                seen.add(identity)
                label = source
                if key == "vector_db_results":
                    label += f" - score {hit['similarity']:.2f}"
                parts.append(
                    f"[{len(parts) + 1}] Source: {hit['source']} ({label})\n{hit['text']}"
                )
        for hit in results["web_search_results"]:
            if hit["url"] in seen:
                continue
            seen.add(hit["url"])
            parts.append(
                f"[{len(parts) + 1}] Source: {hit['title']} [Simulated web example]\n"
                f"URL: {hit['url']}\n{hit['snippet']}"
            )
        return "\n---\n".join(parts)

    def generate_prompt(self, user_query: str, context: str) -> str:
        return build_prompt(user_query, context)

    def answer_query(
        self, user_query: str, generate_llm_answer: bool = True, **kwargs
    ) -> Dict:
        """
        Complete workflow: Query → Context → Prompt → LLM Answer

        Args:
            generate_llm_answer: Whether to call LLM for answer generation
        """
        # Get context from all sources
        results = self.query(user_query, **kwargs)

        # Generate prompt
        prompt = self.generate_prompt(user_query, results["combined_context"])

        results["prompt"] = prompt
        results["prompt_length"] = len(prompt)

        # Generate LLM answer if requested
        if generate_llm_answer and results["combined_context"]:
            try:
                from src.llm_client import LLMClient

                print("\n🤖 Generating answer with Ollama...")
                llm_client = LLMClient()  # Ollama default

                llm_response = llm_client.generate_answer(
                    query=user_query, context=results["combined_context"]
                )

                results["llm_answer"] = llm_response["answer"]
                results["llm_model"] = llm_response["model"]
                results["llm_usage"] = llm_response["usage"]
                results["llm_success"] = llm_response["success"]

                if llm_response["success"]:
                    usage = llm_response.get("usage", {})
                    output_tokens = usage.get("output_tokens", 0)
                    print(f"   ✅ Answer generated ({output_tokens} tokens)\n")
                else:
                    results["llm_error"] = llm_response.get(
                        "error", "Ollama request failed"
                    )

            except Exception as e:
                print(f"   ⚠️ LLM error: {e}\n")
                results["llm_answer"] = f"LLM Error: {str(e)}"
                results["llm_error"] = str(e)
                results["llm_success"] = False

        return results
