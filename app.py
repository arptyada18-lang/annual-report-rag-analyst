
import os
import hashlib
import streamlit as st

from backend.pdf_processor import extract_pdf
from backend.text_chunker import chunk_pages
from backend.rag_engine import RAGEngine
from backend.llm_engine import LLMEngine


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Annual Report RAG Analyst",
    page_icon="📊",
    layout="wide"
)


# ---------------- API CONFIGURATION ----------------

def configure_api():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets["GROQ_API_KEY"]
        except Exception:
            api_key = None

    if api_key:
        os.environ["GROQ_API_KEY"] = api_key

    return bool(api_key)


# ---------------- SESSION STATE ----------------

if "rag_engine" not in st.session_state:
    st.session_state.rag_engine = None

if "indexed_hash" not in st.session_state:
    st.session_state.indexed_hash = None

if "pdf_metadata" not in st.session_state:
    st.session_state.pdf_metadata = None


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: #e5e7eb;
}
[data-testid="stSidebar"] {
    background-color: #111827;
}
.block-container {
    padding-top: 2rem;
}
.main-title {
    font-size: 32px;
    font-weight: 800;
    color: #60a5fa;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("## 📊 Annual Report AI")
    st.caption("Financial Intelligence Platform")

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload Company Annual Report",
        type=["pdf"]
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "PDF Analyzer",
            "Financial Ratios",
            "Debt Risk Analysis",
            "Management Commentary",
            "AI Assistant"
        ]
    )

    st.divider()

    st.caption("Powered by RAG + Groq AI")


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">Annual Report RAG Analyst</div>',
    unsafe_allow_html=True
)

st.caption(
    "AI-powered financial intelligence and document analysis."
)

st.divider()


# ---------------- PDF INDEXING ----------------

current_hash = None

if uploaded_file is not None:

    pdf_bytes = uploaded_file.getvalue()

    current_hash = hashlib.sha256(
        pdf_bytes
    ).hexdigest()

    if st.session_state.indexed_hash != current_hash:

        st.info(
            "New report detected. Index the PDF to begin analysis."
        )

        if st.button(
            "🚀 Process and Index Annual Report",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Extracting PDF and creating AI embeddings..."
                ):

                    extracted = extract_pdf(pdf_bytes)

                    pages = extracted["pages"]

                    chunks = chunk_pages(
                        pages,
                        chunk_size=1200,
                        overlap=200
                    )

                    if not chunks:
                        st.error(
                            "No readable text found in this PDF. "
                            "Scanned PDFs require OCR."
                        )
                        st.stop()

                    rag = RAGEngine()

                    result = rag.index_chunks(chunks)

                    st.session_state.rag_engine = rag

                    st.session_state.indexed_hash = current_hash

                    st.session_state.pdf_metadata = {
                        **extracted["metadata"],
                        "filename": uploaded_file.name,
                        "total_chunks": result["indexed_chunks"]
                    }

                st.success(
                    "Annual report indexed successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"PDF processing failed: {error}"
                )

    else:

        st.success("Annual report is indexed and ready.")


# ---------------- INDEX STATUS ----------------

is_ready = (
    st.session_state.rag_engine is not None
    and current_hash is not None
    and st.session_state.indexed_hash == current_hash
)


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.subheader("📈 Financial Overview")

    metadata = st.session_state.pdf_metadata or {}

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Report Status",
        "Ready" if is_ready else "Pending"
    )

    col2.metric(
        "Total Pages",
        metadata.get("total_pages", 0)
    )

    col3.metric(
        "Indexed Chunks",
        metadata.get("total_chunks", 0)
    )

    st.divider()

    st.subheader("🚀 Intelligence Modules")

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            "📊 Financial Ratios\n\n"
            "Liquidity, profitability and leverage analysis."
        )

        st.info(
            "⚠️ Debt Risk Analysis\n\n"
            "Borrowings, obligations and financial risks."
        )

    with col2:

        st.info(
            "📑 Management Commentary\n\n"
            "Management discussion and business outlook."
        )

        st.info(
            "🤖 AI Assistant\n\n"
            "Ask questions directly from your annual report."
        )


# ---------------- PDF ANALYZER ----------------

elif page == "PDF Analyzer":

    st.subheader("📄 PDF Document Analyzer")

    if is_ready:

        metadata = st.session_state.pdf_metadata

        st.write(
            "**Document:**",
            metadata["filename"]
        )

        st.write(
            "**Pages:**",
            metadata["total_pages"]
        )

        st.write(
            "**Extracted pages:**",
            metadata["extracted_pages"]
        )

        st.write(
            "**Indexed chunks:**",
            metadata["total_chunks"]
        )

    else:

        st.warning(
            "Upload and index an annual report first."
        )


# ---------------- AI ASSISTANT ----------------

elif page == "AI Assistant":

    st.subheader("🤖 Annual Report AI Assistant")

    st.caption(
        "Ask questions about financial statements, "
        "debt, risks and management commentary."
    )

    if not is_ready:

        st.warning(
            "Please upload and index a PDF first."
        )

    else:

        question = st.text_area(
            "Enter your question",
            placeholder=(
                "Example: What are the major debt risks "
                "mentioned in this annual report?"
            )
        )

        if st.button(
            "🔍 Analyze Report",
            type="primary"
        ):

            if not question.strip():

                st.warning("Please enter a question.")

            elif not configure_api():

                st.error(
                    "GROQ_API_KEY is missing. "
                    "Configure it in your environment or "
                    "Streamlit secrets."
                )

            else:

                try:

                    with st.spinner(
                        "Searching report and generating analysis..."
                    ):

                        rag = st.session_state.rag_engine

                        retrieval = rag.build_context(
                            question,
                            top_k=6
                        )

                        context = retrieval["context"]

                        if not context:

                            st.warning(
                                "No relevant information found "
                                "in the uploaded report."
                            )

                        else:

                            llm = LLMEngine()

                            answer = llm.generate_answer(
                                question,
                                context
                            )

                            st.markdown("## 📋 AI Analysis")

                            st.markdown(answer)

                            st.divider()

                            st.subheader(
                                "📚 Retrieved Sources"
                            )

                            for source in retrieval["sources"]:

                                with st.expander(
                                    f"Page {source['page_number']} "
                                    f"| Relevance: "
                                    f"{source['similarity_score']:.3f}"
                                ):

                                    st.write(source["text"])

                except Exception as error:

                    st.error(
                        f"Analysis failed: {error}"
                    )


# ---------------- FINANCIAL MODULES ----------------

elif page == "Financial Ratios":

    st.subheader("📊 Financial Ratio Analyzer")

    st.info(
        "Financial statement extraction and ratio "
        "calculation engine will be implemented next."
    )


elif page == "Debt Risk Analysis":

    st.subheader("⚠️ Debt Risk Analyzer")

    st.info(
        "Debt risk scoring and borrowing analysis "
        "will be implemented next."
    )


elif page == "Management Commentary":

    st.subheader("📑 Management Commentary Analyzer")

    st.info(
        "Management discussion extraction and sentiment "
        "analysis will be implemented next."
    )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Annual Report RAG Analyst | Python | Streamlit | FAISS | Groq"
)
