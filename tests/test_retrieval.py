"""Offline unit tests. Run with python -m unittest discover -s tests."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import requests

from src.context_sources.file_system import DocumentLoader, TextChunker
from src.context_sources.web_search import WebSearchRetriever
from src.llm_client import LLMClient
from src.orchestrator import MCPOrchestrator


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.search = MCPOrchestrator.__new__(MCPOrchestrator)
        self.search.file_system = Mock()
        self.search.vector_db = Mock()
        self.search.web_search = WebSearchRetriever()
        text = {"text": "React.memo", "source": "react.md", "chunk_id": 0}
        self.search.file_system.search_all.return_value = [text]
        self.search.vector_db.search.return_value = [
            dict(text, chunk_id="0", similarity=0.55)
        ]

    def test_greeting_stops_before_inference(self):
        with patch("src.llm_client.requests.post") as post:
            result = self.search.answer_query("Hi!")
            self.assertTrue(result["metadata"]["is_greeting"])
            self.search.vector_db.search.assert_not_called()
            post.assert_not_called()

    def test_greeting_inside_a_word(self):
        for query in ("git history", "this code", "which library?", "ORM"):
            self.assertEqual(self.search._decide_sources(query), ["vector_db"])

    def test_note_query_deduplicates_by_source_and_chunk(self):
        r = self.search.answer_query("my React notes", generate_llm_answer=False)
        self.assertEqual(r["sources_used"], ["file_system", "vector_db"])
        self.assertEqual(r["combined_context"].count("react.md"), 1)
        self.assertIn("[1]", r["combined_context"])
        self.assertNotIn("[2]", r["combined_context"])

    def test_current_info_only_uses_marked_examples(self):
        r = self.search.query("latest Python updates", top_k_per_source=1)
        self.assertEqual(r["sources_used"], ["vector_db", "web_search"])
        self.assertEqual(len(r["web_search_results"]), 1)
        self.assertIn("[2]", r["combined_context"])
        self.assertIn("Simulated web example", r["combined_context"])
        self.assertEqual(self.search.web_search.search("unknown framework"), [])

    def test_disabled_web_source(self):
        self.search.web_search = None
        self.assertEqual(
            self.search.query("latest Python")["sources_used"], ["vector_db"]
        )

    def test_manual_selection(self):
        r = self.search.query("react", auto_select_sources=False, use_vector_db=False)
        self.assertEqual(r["sources_used"], ["file_system"])
        self.search.vector_db.search.assert_not_called()

    def test_ollama_request_uses_shown_prompt(self):
        reply = Mock(status_code=200)
        reply.json.return_value = {
            "response": "Hello [1]",
            "prompt_eval_count": 125,
            "eval_count": 3,
        }
        with patch("src.llm_client.requests.post", return_value=reply) as post:
            result = self.search.answer_query("React")
            self.assertEqual(post.call_args.kwargs["json"]["prompt"], result["prompt"])
            self.assertEqual(result["llm_answer"], "Hello [1]")
            self.assertEqual(result["llm_usage"]["output_tokens"], 3)

    def test_ollama_unavailable(self):
        with patch(
            "src.llm_client.requests.post",
            side_effect=requests.exceptions.ConnectionError,
        ):
            r = LLMClient().generate_answer("Question", "Context")
            self.assertFalse(r["success"])
            self.assertIn("ollama serve", r["answer"])


class LocalTests(unittest.TestCase):
    def test_valid_documents(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "sample.md").write_text("Örnek", encoding="utf-8")
            (path / "other.unknown").write_text("Ignored", encoding="utf-8")
            self.assertEqual(
                DocumentLoader(tmp).load_all_documents(), {"sample.md": "Örnek"}
            )

    def test_chunk_overlap(self):
        with patch("tiktoken.get_encoding") as get:
            get.return_value.encode_ordinary.side_effect = list
            get.return_value.decode.side_effect = "".join
            chunker = TextChunker(4, 1)
            self.assertEqual(
                [c["text"] for c in chunker.chunk_text("abcdeft", "a")],
                ["abcd", "deft"],
            )
            self.assertEqual(chunker.chunk_text("", "a"), [])

    def test_prevent_infinite_chunk_loop(self):
        for size, overlap in [(1, 1), (0, 0), (5, -1)]:
            with self.assertRaises(ValueError):
                TextChunker(size, overlap)
