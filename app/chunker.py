def chunking(
    pdf_text: list[str], chunk_size: int = 250, overlap: int = 50
) -> list[str]:
    text = "\n".join(page.strip() for page in pdf_text if page.strip())
    if not text or not text.strip():
        return []

    start: int = 0
    sentence_break: list[str] = ["?", ".", "!", " ", "\n"]
    all_chunks: list[str] = []

    if chunk_size <= 0 or overlap <= 0 or chunk_size <= overlap:
        raise ValueError("Invalid chunk sizes")

    while start < len(text):
        end: int = min(start + chunk_size, len(text))

        if end == len(text):
            all_chunks.append(text[start:end].strip())

        boundary = max(text.rfind(s, start, end) for s in sentence_break)

        if boundary > start + (chunk_size // 2):
            end = boundary + 1
        else:
            end = start + chunk_size

        chunks: str = text[start:end].strip()
        if chunks:
            all_chunks.append(chunks)

        start = max(start + 1, end - overlap)
    return all_chunks
