
import streamlit as st
import fitz
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Annual Report RAG Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
.metric-card {
    background: #172033;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #263449;
}
.main-title {
    font-size: 30px;
    font-weight: 800;
    color: #60a5fa;
}
.subtitle {
    color: #94a3b8;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("## 📊 Annual Report AI")
    st.caption("Financial Intelligence Platform")

    st.divider()

    st.markdown("### 📄 Upload Annual Report")

    uploaded_file = st.file_uploader(
        "Upload company PDF",
        type=["pdf"]
    )

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Select Module",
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
    st.caption("Version 1.0 | AI Financial Analyst")


# ---------------- HEADER ----------------

st.markdown(
    '<div class="main-title">Annual Report RAG Analyst</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI-powered financial intelligence and annual report analysis</div>',
    unsafe_allow_html=True
)

st.divider()

# ---------------- PDF PROCESSING ----------------

if uploaded_file is not None:

    pdf_bytes = uploaded_file.read()
    pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")

    total_pages = len(pdf_document)

    full_text = ""

    for page_number, pdf_page in enumerate(pdf_document):
        full_text += (
            f"\\n[Page {page_number + 1}]\\n"
            + pdf_page.get_text()
        )

    st.session_state["pdf_text"] = full_text
    st.session_state["pdf_name"] = uploaded_file.name
    st.session_state["pdf_pages"] = total_pages

    st.success(
        f"PDF uploaded successfully! {total_pages} pages detected."
    )

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.subheader("📈 Financial Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Report Status",
            "Uploaded" if uploaded_file else "Pending"
        )

    with col2:
        st.metric(
            "Total Pages",
            st.session_state.get("pdf_pages", 0)
        )

    with col3:
        st.metric(
            "AI Analysis",
            "Coming Soon"
        )

    st.divider()

    st.subheader("🚀 Available Intelligence Modules")

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            "📊 Financial Ratios\n\n"
            "Analyze liquidity, profitability and leverage."
        )

        st.info(
            "⚠️ Debt Risk Analysis\n\n"
            "Understand borrowings and financial obligations."
        )

    with col2:
        st.info(
            "📑 Management Commentary\n\n"
            "Explore management discussion and analysis."
        )

        st.info(
            "🤖 AI Assistant\n\n"
            "Ask questions about your annual report."
        )

    st.divider()

    st.caption(
        "Upload an annual report PDF to begin your analysis."
    )

# ---------------- PDF ANALYZER ----------------

elif page == "PDF Analyzer":

    st.subheader("📄 PDF Document Analyzer")

    if "pdf_text" in st.session_state:

        st.write(
            "Document: " + st.session_state["pdf_name"]
        )

        st.write(
            "Pages: " + str(st.session_state["pdf_pages"])
        )

        with st.expander("Preview extracted text"):
            st.text(st.session_state["pdf_text"][:10000])

    else:
        st.warning("Please upload an annual report PDF first.")

# ---------------- OTHER MODULES ----------------

elif page == "Financial Ratios":

    st.subheader("📊 Financial Ratios")
    st.info("Financial ratio calculation engine will be added in Phase 2.")

elif page == "Debt Risk Analysis":

    st.subheader("⚠️ Debt Risk Analysis")
    st.info("Debt analysis engine will be added in Phase 2.")

elif page == "Management Commentary":

    st.subheader("📑 Management Commentary")
    st.info("Management commentary extraction will be added in Phase 2.")

elif page == "AI Assistant":

    st.subheader("🤖 Ask Your Annual Report")

    question = st.text_input(
        "Ask a question about your company"
    )

    if st.button("Ask AI"):
        if question.strip():
            st.info(
                "RAG question-answering engine is under development."
            )
        else:
            st.warning("Please enter a question.")

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Annual Report RAG Analyst | Built with Python and Streamlit"
)
