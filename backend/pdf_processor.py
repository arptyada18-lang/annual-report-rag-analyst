
import fitz
import hashlib


def extract_pdf_pages(pdf_bytes):
    """
    Extract text from every page of an uploaded PDF.
    Keeps original page numbers for citations.
    """

    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    try:
        document = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

    except Exception as error:
        raise ValueError(
            f"Unable to read PDF: {error}"
        )

    if document.page_count == 0:
        document.close()
        raise ValueError("PDF contains no pages.")

    pages = []

    try:
        for page_index, page in enumerate(document):

            text = page.get_text("text")

            pages.append({
                "page_number": page_index + 1,
                "text": text.strip(),
                "has_text": bool(text.strip())
            })

    finally:
        document.close()

    return pages


def get_document_metadata(pdf_bytes, pages):
    """
    Generate basic document metadata.
    """

    total_pages = len(pages)

    extracted_pages = sum(
        1 for page in pages
        if page["has_text"]
    )

    total_characters = sum(
        len(page["text"])
        for page in pages
    )

    document_hash = hashlib.sha256(
        pdf_bytes
    ).hexdigest()

    return {
        "document_hash": document_hash,
        "total_pages": total_pages,
        "extracted_pages": extracted_pages,
        "empty_pages": total_pages - extracted_pages,
        "total_characters": total_characters
    }


def extract_pdf(pdf_bytes):
    """
    Main PDF processing function.
    """

    pages = extract_pdf_pages(pdf_bytes)

    metadata = get_document_metadata(
        pdf_bytes,
        pages
    )

    return {
        "pages": pages,
        "metadata": metadata
    }
  
