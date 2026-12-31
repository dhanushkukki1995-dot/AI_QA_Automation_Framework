"""QAForge | Read local document text for review without storing the uploaded file."""

from io import BytesIO
from zipfile import BadZipFile, ZipFile

from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from lxml import etree
from pypdf import PdfReader
from pypdf.errors import PdfReadError

router = APIRouter()
MAX_BYTES = 5 * 1024 * 1024
MAX_CHARS = 100_000
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def word_text(raw: bytes) -> str:
    """Read paragraphs and table cells in document order, ignoring embedded files."""
    with ZipFile(BytesIO(raw)) as archive:
        part = archive.getinfo("word/document.xml")
        if part.file_size > 12 * 1024 * 1024 or part.flag_bits & 1:
            raise ValueError("Use a smaller, unencrypted Word document.")
        parser = etree.XMLParser(
            resolve_entities=False, load_dtd=False, no_network=True
        )
        root = etree.fromstring(archive.read(part), parser)
    return "\n".join(
        "".join(node.text or "" for node in p.iter(WORD + "t"))
        for p in root.iter(WORD + "p")
    )


def pdf_text(raw: bytes) -> str:
    reader = PdfReader(BytesIO(raw))
    if reader.is_encrypted:
        raise ValueError("Use an unlocked PDF.")
    if len(reader.pages) > 30:
        raise ValueError("Choose a PDF with 30 pages or fewer.")
    return "\n".join(page.extract_text() or "" for page in reader.pages)


@router.post("/extract/{kind}")
async def extract(kind: str, request: Request):
    """Limit input size before invoking any parser. Generation remains a separate action."""
    if kind not in {"pdf", "docx", "txt"}:
        raise HTTPException(415, "Choose a PDF, DOCX or UTF-8 TXT file.")
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > MAX_BYTES:
            raise HTTPException(413, "The maximum document size is 5 MB.")
        data.extend(chunk)
    try:
        if kind == "txt":
            text = data.decode("utf-8-sig")
        else:
            parser = pdf_text if kind == "pdf" else word_text
            text = await run_in_threadpool(parser, bytes(data))
    except (
        BadZipFile,
        KeyError,
        PdfReadError,
        UnicodeError,
        etree.XMLSyntaxError,
        OSError,
    ) as error:
        raise HTTPException(
            422, "Could not read this file. Try copying its text instead."
        ) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    text = text.replace("\r\n", "\n").strip()
    if not text or "\x00" in text:
        raise HTTPException(422, "No readable text found. Scans need OCR first.")
    if len(text) > MAX_CHARS:
        raise HTTPException(
            413, "Extracted text exceeds 100,000 characters. Upload a shorter section."
        )
    return {"text": text}
