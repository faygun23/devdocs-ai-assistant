# DevDocs AI Assistant

[Turkish guide](README.tr.md) · [Project report](docs/project-report.pdf) · [Implementation notes](docs/implementation.md)

Search a small collection of developer notes, inspect which passages matched, and ask a local Ollama model to answer with numbered references. The command line and Streamlit app use the same retrieval code.

**Example question** — *How to prevent React re-renders?*

| Rank | Passage retrieved from the sample collection | Score |
| ---: | --- | ---: |
| 1 | The [React guide](data/documents/react_basics.md) recommends `React.memo` for expensive components. | 0.49 |
| 2 | [Migration notes](data/documents/react_notes.md) describe memoizing expensive renders. | 0.47 |
| 3 | The [Git reference](data/documents/git_commands.md) covers unrelated version control tasks. | 0.34 |

These are retrieval results for the included files. The third match shows a limitation of always requesting three passages. Scores rank chunks by distance. A high rank alone cannot establish the answer's accuracy.

## Run locally

Use Python 3.11 or 3.12 in a virtual environment. Run the following PowerShell commands from the repository root. On macOS and Linux, activate the environment with `source .venv/bin/activate`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py --keyword "useEffect"
python main.py --no-llm --query "How to prevent React re-renders?"
```

The first search only loads the local files and tokenizer. The second builds a persistent ChromaDB index with [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). Allow network access for the first tokenizer and model downloads.

For generated answers, install [Ollama](https://ollama.com/download) and start its local service. Run `ollama serve` if the service is stopped.

```bash
ollama pull llama3:8b
python main.py
```

For the browser interface, run `python -m streamlit run app.py`. Clear **Generate answer with Ollama** in the sidebar to work with retrieval alone. In the CLI, try `help`, `stats`, or `quit`. Set `OLLAMA_MODEL` to select another installed model.

## How a query travels

```mermaid
flowchart TD
    A["CLI or Streamlit"] --> B{"Route the question"}
    B -->|Greeting| C["Reply locally"]
    B -->|Notes or files| D["Phrase search"]
    B -->|Technical question| E["MiniLM and ChromaDB"]
    B -->|Time-sensitive terms| F["Simulated web snippets"]
    D --> G["Merge and number passages"]
    E --> G
    F --> G
    G --> H["Inspect sources"]
    G --> I["Optional Ollama answer"]
```

The project implements retrieval-augmented generation (RAG) in Python. The course assignment uses the term *MCP* for context orchestration. The repository runs in one process and exposes no standard MCP server endpoint. The web branch uses fixed demo snippets. Use `--no-web` to disable it.

## Add documents

Place trusted Markdown, TXT, PDF or DOCX files directly in `data/documents/`. After a change, stop the app and move the generated `data/vector_db/` directory out of the project. Restart to rebuild the index. New local notes and the Chroma database are ignored by Git. Changes to the five tracked examples are still tracked.

## Verify

```bash
python -m unittest discover -s tests -v
```

Set `DEVDOCS_INTEGRATION=1` to include the real MiniLM and ChromaDB test. It builds a temporary index and checks three queries and a second initialization. The [original walkthroughs](examples/) remain available for manual inspection.

## Authors

Mehmet Furkan Turan · Mustafa Murat Hazneci · Fatih Aygün

Çankaya University, CENG 517 — Cognitive Aspects of Natural Language Processing, Fall 2025–2026.
