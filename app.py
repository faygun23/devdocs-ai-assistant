"""
DevDocs AI Assistant - Streamlit Web UI
"""

import time

import streamlit as st

from src.orchestrator import MCPOrchestrator

# Page config
st.set_page_config(
    page_title="DevDocs AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .source-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.875rem;
        font-weight: 600;
        margin: 0.25rem;
    }
    .badge-file {
        background-color: #e3f2fd;
        color: #1976d2;
    }
    .badge-vector {
        background-color: #f3e5f5;
        color: #7b1fa2;
    }
    .badge-web {
        background-color: #e8f5e9;
        color: #388e3c;
    }
    .result-card {
        background-color: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.5rem;
    }
    .stTextInput>div>div>input {
        font-size: 1.1rem;
    }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def initialize_orchestrator():
    """Orchestrator'ı initialize et (sadece bir kez)"""
    with st.spinner("🔄 Initializing AI Assistant..."):
        orchestrator = MCPOrchestrator(use_web_search=True)
    return orchestrator


def display_greeting():
    """Greeting message"""
    st.markdown(
        """
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 2rem; border-radius: 1rem; color: white; margin-bottom: 2rem;'>
        <h2 style='margin: 0; color: white;'>👋 Welcome to DevDocs AI Assistant!</h2>
        <p style='margin: 0.5rem 0 0 0; opacity: 0.9;'>
            I help you find information from your code documentation using AI-powered search.
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📂 File System")
        st.markdown("Search through your local documents (PDF, DOCX, Markdown)")

    with col2:
        st.markdown("### 🧠 Vector DB")
        st.markdown("Semantic search with AI embeddings for intelligent matching")

    with col3:
        st.markdown("### 🌐 Web Demo (mock)")
        st.markdown(
            "Explore simulated results from fixed examples. No live web requests."
        )


def display_example_queries():
    """Example query buttons"""
    st.markdown("### 💡 Try these example queries:")

    col1, col2 = st.columns(2)

    examples = [
        "How to prevent infinite useEffect loops in React?",
        "Python best practices for error handling",
        "How to undo my last git commit?",
        "What are the latest React 18 features?",
        "Show me my React performance notes",
        "Difference between git merge and rebase",
    ]

    for i, example in enumerate(examples):
        col = col1 if i % 2 == 0 else col2
        with col:
            if st.button(f"📌 {example}", key=f"example_{i}", use_container_width=True):
                st.session_state.next_query = example
                st.rerun()


def display_results(results: dict):
    """Display search results beautifully"""

    # Greeting detection
    if results.get("metadata", {}).get("is_greeting", False):
        st.info(
            "👋 Hello! Please ask me a technical question about your documentation."
        )
        return

    # No results
    if results["metadata"]["total_results"] == 0:
        st.warning("⚠️ No relevant documentation found. Try rephrasing your query.")
        return

    # Results header
    st.markdown("---")
    st.markdown("## 📊 Search Results")

    # Sources used
    sources_html = ""
    if "file_system" in results["sources_used"]:
        sources_html += '<span class="source-badge badge-file">📂 File System</span>'
    if "vector_db" in results["sources_used"]:
        sources_html += '<span class="source-badge badge-vector">🧠 Vector DB</span>'
    if "web_search" in results["sources_used"]:
        sources_html += '<span class="source-badge badge-web">🌐 Web Demo (mock)</span>'

    st.markdown(f"**Sources used:** {sources_html}", unsafe_allow_html=True)
    st.markdown(f"**Total results:** {results['metadata']['total_results']}")

    # Display results by source
    tabs_list = [
        "🗄️ Vector DB",
        "📂 File System",
        "🌐 Web Demo (mock)",
        "📝 Combined Context",
    ]

    # LLM answer varsa tab ekle
    if results.get("llm_answer"):
        tabs_list.append("🤖 LLM Answer")

    tabs = st.tabs(tabs_list)

    # Tab 1: Vector DB
    with tabs[0]:
        if results["vector_db_results"]:
            st.markdown(
                f"### Found {len(results['vector_db_results'])} semantic matches"
            )

            for i, result in enumerate(results["vector_db_results"], 1):
                with st.expander(
                    f"**{i}. {result['source']}** (Score: {result['similarity']:.2f})"
                ):
                    st.markdown(f"**Chunk ID:** {result['chunk_id']}")
                    st.markdown(f"**Tokens:** {result['tokens']}")
                    st.markdown("**Content:**")
                    st.code(result["text"], language=None)
        else:
            st.info("No Vector DB results for this query.")

    # Tab 2: File System
    with tabs[1]:
        if results["file_system_results"]:
            st.markdown(
                f"### Found {len(results['file_system_results'])} keyword matches"
            )

            for i, result in enumerate(results["file_system_results"], 1):
                with st.expander(
                    f"**{i}. {result['source']}** (Score: {result['score']})"
                ):
                    st.markdown(f"**Chunk ID:** {result['chunk_id']}")
                    st.markdown("**Content:**")
                    st.code(result["text"], language=None)
        else:
            st.info("No File System results for this query.")

    # Tab 3: Web Demo
    with tabs[2]:
        if results["web_search_results"]:
            st.markdown(
                f"### Found {len(results['web_search_results'])} simulated web results"
            )

            for i, result in enumerate(results["web_search_results"], 1):
                st.markdown(f"**{i}. [{result['title']}]({result['url']})**")
                st.markdown(f"🌐 Source: `{result['source']}`")
                st.markdown(result["snippet"])
                st.markdown("---")
        else:
            st.info("No Web Demo results for this query.")

    # Tab 4: Combined Context
    with tabs[3]:
        st.markdown("### 📝 Combined Context (LLM-Ready)")
        st.markdown(
            f"**Total length:** {results['metadata']['context_length']:,} characters"
        )

        st.caption("The numbered excerpts below are provided to the local model.")
        st.code(results["combined_context"], language=None, wrap_lines=True)

    # Tab 5: LLM Answer (YENİ!)
    if results.get("llm_answer"):
        with tabs[4]:
            st.markdown("### 🤖 AI-Generated Answer")

            if results.get("llm_success"):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(f"**Model:** `{results.get('llm_model', 'Unknown')}`")

                with col2:
                    if results.get("llm_usage"):
                        usage = results["llm_usage"]
                        st.metric("Output Tokens", usage["output_tokens"])

                st.markdown("---")

                # Answer with nice formatting
                st.text(results["llm_answer"])

                # Token info
                if results.get("llm_usage"):
                    usage = results["llm_usage"]
                    st.caption(
                        f"📊 Tokens: {usage['input_tokens']} input, {usage['output_tokens']} output"
                    )

            else:
                st.error("❌ Failed to generate answer")
                st.code(results.get("llm_error", "Unknown error"))


def sidebar_stats(orchestrator):
    """Sidebar with statistics"""
    st.sidebar.markdown("## 📊 System Stats")

    stats_fs = orchestrator.file_system.get_stats()
    stats_vdb = orchestrator.vector_db.get_stats()

    st.sidebar.metric("📄 Documents", stats_fs["total_documents"])
    st.sidebar.metric("📦 Chunks", stats_fs["total_chunks"])
    st.sidebar.metric("🔢 Total Tokens", f"{stats_fs['total_tokens']:,}")
    st.sidebar.metric("🧠 Vector DB Size", stats_vdb["total_documents"])

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📚 Documents")
    for doc in stats_fs["documents"]:
        st.sidebar.markdown(f"- `{doc}`")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⚙️ Configuration")
    st.sidebar.markdown("**Embedding Model:**")
    st.sidebar.code(stats_vdb["embedding_model"], language=None)
    st.sidebar.markdown(f"**Vector Dimensions:** {stats_vdb['embedding_dimensions']}")
    st.sidebar.markdown(
        f"**Web Demo (mock):** {'✅ Enabled' if orchestrator.web_search else '❌ Disabled'}"
    )


def main():
    # Header
    st.markdown(
        '<h1 class="main-header">🤖 DevDocs AI Assistant</h1>', unsafe_allow_html=True
    )
    st.markdown(
        '<p class="sub-header">Multi-Source Code Documentation Helper</p>',
        unsafe_allow_html=True,
    )

    # Initialize orchestrator
    orchestrator = initialize_orchestrator()

    # Sidebar stats
    sidebar_stats(orchestrator)
    use_llm = st.sidebar.checkbox("Generate answer with Ollama", value=True)

    # Main area
    if "messages" not in st.session_state:
        st.session_state.messages = []
        display_greeting()

    if "next_query" in st.session_state:
        st.session_state.main_query_input = st.session_state.pop("next_query")

    # Query input
    st.markdown("### 🔍 Ask a Question")

    # Use session state for input persistence

    query = st.text_input(
        "Enter your question:",
        placeholder="e.g., How to optimize React component performance?",
        label_visibility="collapsed",
        key="main_query_input",
    )

    col1, col2, col3 = st.columns([1, 1, 4])
    with col1:
        search_button = st.button("🔍 Search", type="primary", use_container_width=True)
    with col2:
        clear_button = st.button("🗑️ Clear", use_container_width=True)

    if clear_button:
        st.session_state.messages = []
        st.session_state.next_query = ""
        st.rerun()

    # Process query
    if search_button and query:
        with st.spinner("Retrieving documentation…"):
            start_time = time.time()

            try:
                results = orchestrator.answer_query(
                    query,
                    auto_select_sources=True,
                    top_k_per_source=3,
                    generate_llm_answer=use_llm,
                )

                elapsed_time = time.time() - start_time

                # Display results
                display_results(results)

                # Add to history
                st.session_state.messages.append(
                    {"query": query, "results": results, "time": elapsed_time}
                )

                st.session_state.messages = st.session_state.messages[-5:]
                # Footer
                st.markdown("---")
                st.caption(f"⏱️ Search completed in {elapsed_time:.2f} seconds")

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    elif search_button and not query:
        st.warning("⚠️ Please enter a question first!")

    # Show example queries if no search yet
    if not st.session_state.messages:
        st.markdown("---")
        display_example_queries()

    # Query history
    if st.session_state.messages:
        st.markdown("---")
        st.markdown("### 📜 Query History")

        for i, msg in enumerate(reversed(st.session_state.messages[-5:]), 1):
            with st.expander(f"**{i}. {msg['query']}** ({msg['time']:.2f}s)"):
                st.markdown(f"**Sources:** {', '.join(msg['results']['sources_used'])}")
                st.markdown(
                    f"**Results:** {msg['results']['metadata']['total_results']}"
                )


if __name__ == "__main__":
    main()
