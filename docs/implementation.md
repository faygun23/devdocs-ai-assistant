# Reading the implementation

[Return to the README](../README.md) · [Course report](project-report.pdf)

The original report records a classroom demonstration in December 2025. Its five scenarios illustrate the design. They do not establish an accuracy rate or a guarantee against unsupported answers. The repository edition replaces the cover and retains the body of the report.

| Component | What the code does |
| --- | --- |
| [Document loading](../src/context_sources/file_system.py) | Reads top-level Markdown, TXT, PDF and DOCX files. Splits them into 512-token windows with 50-token overlap using `cl100k_base`. Literal search counts occurrences of the complete phrase, ignoring case. |
| [Vector search](../src/context_sources/vector_db.py) | Encodes chunks into 384 dimensions. The collection is `devdocs_collection`. Chroma's default squared L2 distance is converted to a ranking score with `1 / (1 + distance)`. The cosine description in the report differs from this implementation. |
| [Web examples](../src/context_sources/web_search.py) | Returns fixed snippets for React, Python, Django, databases and Git. Unknown topics return an empty list. No search provider is called. |
| [Routing](../src/orchestrator.py) | Greetings skip retrieval. Other queries use vector search. File-related phrases add literal search, and time-related words can add simulated snippets. Local passages with the same filename and chunk ID share a single citation. |
| [Generation](../src/llm_client.py) | Sends the numbered context and question to the local Ollama HTTP API. An instruction asks for citations. Inspect the excerpts to verify the answer. |

## Repeating the check

The repository sample contains five Markdown files. Its migration note has a generic filename and heading. During the repository check the collection contained five chunks with 503 tokens. With MiniLM, the React, Git and Django questions in [the integration test](../tests/test_integration.py) each placed the expected document first. This check exercises retrieval. It does not run Llama.

```powershell
$env:DEVDOCS_INTEGRATION = "1"
python -m unittest discover -s tests -v
```

On macOS or Linux run `DEVDOCS_INTEGRATION=1 python -m unittest discover -s tests -v`.

## Changes for this edition

The CLI has a single response renderer and supports non-interactive retrieval. A short technical term such as `ORM` triggers a search. The greeting `hi` no longer suppresses `git history`. The preview and the Ollama request share one prompt. The app labels simulated sources and uses Streamlit's native code display for copying.

For larger collections, evaluate relevance cutoffs with labeled questions. The default top-three search can return weak matches. The index is populated when empty, so move the old index aside after editing documents. Chroma stores text locally and console output can include the query. Use a trusted machine and avoid exposing the local UI to untrusted networks.

## References

- [MCP architecture and protocol roles](https://modelcontextprotocol.io/docs/learn/architecture)
- [Chroma collections and distance metrics](https://cookbook.chromadb.dev/core/collections/)
- [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
