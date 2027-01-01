"""
File System Retriever - Local dökümanlardan bilgi çeker
"""

import os
from pathlib import Path
from typing import Dict, List, Optional

from src.config import CHUNK_OVERLAP, CHUNK_SIZE

# Document loaders
try:
    import pymupdf as fitz

    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️ PyMuPDF not available, PDF support disabled")

try:
    from docx import Document

    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    print("⚠️ python-docx not available, DOCX support disabled")


class DocumentLoader:
    """Farklı format dökümanları yükler"""

    def __init__(self, docs_path: str):
        self.docs_path = docs_path

    def load_pdf(self, filepath: str) -> str:
        """PDF'den text çıkar"""
        if not PDF_AVAILABLE:
            raise ImportError("PyMuPDF not installed. Run: pip install PyMuPDF")

        with fitz.open(filepath) as doc:
            return "\n".join(page.get_text() for page in doc)

    def load_docx(self, filepath: str) -> str:
        """DOCX'ten text çıkar"""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx not installed. Run: pip install python-docx")

        doc = Document(filepath)
        return "\n".join([para.text for para in doc.paragraphs])

    def load_markdown(self, filepath: str) -> str:
        """Markdown dosyası oku"""
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()

    def load_text(self, filepath: str) -> str:
        """Plain text dosyası oku"""
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()

    def load_document(self, filepath: str) -> Optional[str]:
        """Dosya tipine göre otomatik yükle"""
        ext = Path(filepath).suffix.lower()

        try:
            if ext == ".pdf":
                return self.load_pdf(filepath)
            elif ext == ".docx":
                return self.load_docx(filepath)
            elif ext in [".md", ".markdown"]:
                return self.load_markdown(filepath)
            elif ext == ".txt":
                return self.load_text(filepath)
            else:
                print(f"⚠️ Unsupported format: {ext}")
                return None
        except Exception as e:
            print(f"❌ Error loading {filepath}: {e}")
            return None

    def load_all_documents(self) -> Dict[str, str]:
        """Tüm dökümanları yükle"""
        documents = {}

        if not os.path.exists(self.docs_path):
            print(f"❌ Directory not found: {self.docs_path}")
            return documents

        for filename in sorted(os.listdir(self.docs_path)):
            filepath = os.path.join(self.docs_path, filename)

            if os.path.isfile(filepath) and not os.path.islink(filepath):
                content = self.load_document(filepath)
                if content:
                    documents[filename] = content
                    print(f"✅ Loaded: {filename} ({len(content)} chars)")

        return documents


class TextChunker:
    """Text'i token-based chunks'lara böler"""

    def __init__(self, chunk_size: int = 512, overlap: int = 50):
        if not (0 <= overlap < chunk_size):
            raise ValueError("Expected 0 <= overlap < chunk_size")
        import tiktoken

        self.chunk_size = chunk_size
        self.overlap = overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text: str) -> int:
        """Token sayısını hesapla"""
        return len(self.encoding.encode_ordinary(text))

    def chunk_text(self, text: str, source: str) -> List[Dict]:
        """
        Text'i overlap ile chunk'lara böl

        Returns:
            [
                {
                    "text": "chunk content...",
                    "source": "filename.md",
                    "chunk_id": 0,
                    "tokens": 512,
                    "start_pos": 0,
                    "end_pos": 2500
                },
                ...
            ]
        """
        # Token'lara çevir
        tokens = self.encoding.encode_ordinary(text)
        chunks = []

        start = 0
        chunk_id = 0

        while start < len(tokens):
            # Chunk al
            end = min(start + self.chunk_size, len(tokens))
            chunk_tokens = tokens[start:end]

            # Token'ları text'e çevir
            chunk_text = self.encoding.decode(chunk_tokens)

            chunks.append(
                {
                    "text": chunk_text,
                    "source": source,
                    "chunk_id": chunk_id,
                    "tokens": len(chunk_tokens),
                    "start_pos": start,
                    "end_pos": end,
                }
            )

            # Overlap ile ilerle
            start += self.chunk_size - self.overlap
            chunk_id += 1

            # Son chunk ise break
            if end >= len(tokens):
                break

        return chunks


class FileSystemRetriever:
    """
    Ana File System Retriever class
    Dökümanları yükler, chunk'lar ve basit search yapar
    """

    def __init__(self, docs_path: str):
        self.docs_path = docs_path
        self.loader = DocumentLoader(docs_path)
        self.chunker = TextChunker(chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)

        self.documents = {}  # {filename: content}
        self.chunks = []  # [chunk1, chunk2, ...]
        self.is_initialized = False

    def initialize(self):
        """Dökümanları yükle ve chunk'la"""
        print(f"\n{'=' * 60}")
        print("📂 FILE SYSTEM RETRIEVER - INITIALIZATION")
        print(f"{'=' * 60}")

        # Dökümanları yükle
        print(f"\n📁 Loading documents from: {self.docs_path}")
        self.chunks.clear()
        self.documents = self.loader.load_all_documents()

        if not self.documents:
            raise ValueError(f"No readable documents found in {self.docs_path}")

        # Chunk'la
        print(f"\n✂️ Chunking {len(self.documents)} documents...")
        for filename, content in self.documents.items():
            doc_chunks = self.chunker.chunk_text(content, filename)
            self.chunks.extend(doc_chunks)
            print(f"   → {filename}: {len(doc_chunks)} chunks")

        # Summary
        print(f"\n{'=' * 60}")
        print("✅ Initialization complete!")
        print(f"   📄 Documents: {len(self.documents)}")
        print(f"   📦 Total chunks: {len(self.chunks)}")
        print(f"   🔢 Total tokens: {sum(c['tokens'] for c in self.chunks):,}")
        print(f"{'=' * 60}\n")

        self.is_initialized = True

    def search_by_filename(
        self, filename: str, query: Optional[str] = None
    ) -> List[Dict]:
        """
        Belirli bir dosyadan chunk'ları getir

        Args:
            filename: "react_basics.md"
            query: Optional keyword filter
        """
        if not self.is_initialized:
            raise RuntimeError("Call initialize() first!")

        results = [c for c in self.chunks if c["source"] == filename]

        # Keyword filter
        if query:
            query_lower = query.lower()
            results = [c for c in results if query_lower in c["text"].lower()]

        return results

    def search_all(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Tüm dökümanlardan keyword-based search
        Basit ama etkili: keyword density scoring
        """
        if not self.is_initialized:
            raise RuntimeError("Call initialize() first!")

        query_lower = query.strip().lower()
        if not query_lower or top_k < 1:
            return []
        results = []

        for chunk in self.chunks:
            text_lower = chunk["text"].lower()

            # Score hesapla (keyword count)
            score = text_lower.count(query_lower)

            if score > 0:
                results.append({**chunk, "score": score, "query": query})

        # Score'a göre sırala
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def get_full_document(self, filename: str) -> Optional[str]:
        """Dökümanın tamamını getir"""
        return self.documents.get(filename)

    def list_documents(self) -> List[str]:
        """Mevcut döküman listesi"""
        return list(self.documents.keys())

    def get_stats(self) -> Dict:
        """İstatistikler"""
        return {
            "total_documents": len(self.documents),
            "total_chunks": len(self.chunks),
            "total_tokens": sum(c["tokens"] for c in self.chunks),
            "avg_chunk_size": sum(c["tokens"] for c in self.chunks) / len(self.chunks)
            if self.chunks
            else 0,
            "documents": self.list_documents(),
        }
