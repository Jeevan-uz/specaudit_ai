from fastapi import FastAPI, File, UploadFile, HTTPException
from typing import Annotated
from pathlib import Path
import pymupdf
from app.chunker import chunking
from starlette.datastructures import Headers

app = FastAPI()


@app.post("/api/v1/documents")
def check_documents(file: Annotated[UploadFile, File(...)]):
    file_name: str = file.filename
    file_size: int = file.size

    if file_size >= 15728640:
        raise HTTPException(status_code=413, detail="Payload Too Large")

    if file_size <= 0:
        raise HTTPException(status_code=422, detail="Unprocessable content")

    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Only PDF files are supported")

    pdf_bytes = file.file.read()

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Invalid PDF file")

    start: int = 0
    end: int = 0
    all_pages: list[str] = []
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        for index, page in enumerate(doc, start=1):
            text: str = page.get_text().strip()
            end: int = start + len(text)
            page_span: str = f"({start},{end})"
            raw: str = f"{text}  [page_number:{index} | page_span:{page_span}]"
            all_pages.append(raw)
            start = end

    chunks = chunking(all_pages, chunk_size=250, overlap=50)
    print(chunks)

    return {
        "filename": file.filename,
        "size": file.size,
        "content_type": file.content_type,
        "headers": file.headers,
    }


if __name__ == "__main__":
    pdf_path = Path(__file__).resolve().parent / "files" / "test.pdf"

    with open(pdf_path, "rb") as f:
        uploaded = UploadFile(
            file=f,
            filename=pdf_path.name,
            size=pdf_path.stat().st_size,
            headers=Headers({"content-type": "application/pdf"}),
        )
        check_documents(file=uploaded)
