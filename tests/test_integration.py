"""Opt-in test with the actual embedding model. No Ollama server is needed."""

import os
import tempfile
import unittest

from src.orchestrator import MCPOrchestrator


@unittest.skipUnless(
    os.getenv("DEVDOCS_INTEGRATION") == "1", "requires MiniLM and Chroma"
)
class RetrievalIntegration(unittest.TestCase):
    def test_retrieval_and_persistence(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
            engine = MCPOrchestrator(vector_db_path=directory)
            self.assertEqual(engine.file_system.get_stats()["total_documents"], 5)
            self.assertEqual(engine.vector_db.get_stats()["embedding_dimensions"], 384)
            self.assertGreater(len(engine.file_system.search_all("useEffect")), 0)
            for query, expected in [
                ("How to prevent React re-renders?", "react_basics.md"),
                ("How to undo my last git commit?", "git_commands.md"),
                ("How do I optimize Django ORM queries?", "django_orm.md"),
            ]:
                with self.subTest(query=query):
                    answer = engine.answer_query(query, generate_llm_answer=False)
                    self.assertEqual(answer["vector_db_results"][0]["source"], expected)
            repeat = MCPOrchestrator(vector_db_path=directory)
            self.assertEqual(repeat.vector_db.collection.count(), 5)
