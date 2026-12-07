
def split_text(text, chunk_size=1200, overlap=200):
    """
    Split text into overlapping chunks.
    """

    if not text or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size"
        )

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(start + chunk_size, text_length)

        # Try to end at a word boundary
        if end < text_length:
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = max(0, end - overlap)

        if next_start <= start:
            next_start = end

        start = next_start

    return chunks


def chunk_pages(pages, chunk_size=1200, overlap=200):
    """
    Create chunks from PDF pages.
    Preserve page numbers for citations.
    """

    all_chunks = []

    for page in pages:

        page_number = page.get("page_number")
        page_text = page.get("text", "")

        if not page_text.strip():
            continue

        page_chunks = split_text(
            page_text,
            chunk_size=chunk_size,
            overlap=overlap
        )

        for chunk_index, chunk in enumerate(page_chunks):

            all_chunks.append({
                "chunk_id": len(all_chunks),
                "page_number": page_number,
                "chunk_index": chunk_index,
                "text": chunk
            })

    return all_chunks
  
