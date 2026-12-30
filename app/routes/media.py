from io import BytesIO
from pathlib import Path

from docx import Document
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from groq import Groq, APIError
from pypdf import PdfReader

from app.config import GROQ_API_KEY
from app.security import get_current_user

router = APIRouter(dependencies=[Depends(get_current_user)])
MAX_BYTES = 5 * 1024 * 1024


def read_upload(file: UploadFile) -> bytes:
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 5 MB")
    return data


@router.post("/documents")
def extract_document(file: UploadFile = File(...)):
    data = read_upload(file)
    suffix = Path(file.filename or "").suffix.lower()
    try:
        if suffix == ".pdf":
            text = "\n".join(p.extract_text() or "" for p in PdfReader(BytesIO(data)).pages)
        elif suffix == ".docx":
            text = "\n".join(p.text for p in Document(BytesIO(data)).paragraphs)
        elif suffix in (".txt", ".md"):
            text = data.decode("utf-8")
        else:
            raise HTTPException(415, "Use a PDF, DOCX, TXT or MD file")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "Couldn't read this file")

    if not text.strip():
        raise HTTPException(422, "No text found. Scanned PDFs aren't supported yet")
    return {"name": file.filename, "text": text[:200_000]}


@router.post("/transcribe")
def transcribe(file: UploadFile = File(...)):
    if not GROQ_API_KEY:
        raise HTTPException(503, "Voice input needs GROQ_API_KEY")
    try:
        result = Groq(api_key=GROQ_API_KEY, timeout=30.0).audio.transcriptions.create(
            file=(file.filename, read_upload(file)),
            model="whisper-large-v3-turbo",
        )
    except APIError:
        raise HTTPException(502, "Transcription failed. Try again")
    return {"text": result.text.strip()}