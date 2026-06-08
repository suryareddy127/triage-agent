import logging

from dotenv import load_dotenv

load_dotenv()
import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from extractor import extract_text
from llm import extract_deal_data
from models import ErrorResponse, TriageResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Pitch Deck Triage Agent",
    description="Extract structured deal data from founder pitch decks (PDF/PPTX)",
    version="1.0.0",
)

ALLOWED_EXTENSIONS = {".pdf", ".pptx"}
MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


@app.get("/")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.post(
    "/triage",
    response_model=TriageResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid file type, empty file, or no extractable text"},
        422: {"model": ErrorResponse, "description": "LLM returned invalid JSON"},
        500: {"model": ErrorResponse, "description": "Server or API connection error"},
    },
)
async def triage_deck(file: UploadFile = File(..., description="Pitch deck file (.pdf or .pptx)")):
    """Upload a pitch deck and receive structured triage data."""
    filename = file.filename or "upload"
    suffix = Path(filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {suffix}. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    contents = await file.read()

    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    if len(contents) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds maximum size of {MAX_FILE_SIZE_MB}MB",
        )

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        logger.info("Processing upload: %s (%d bytes)", filename, len(contents))

        deck_text = extract_text(tmp_path, suffix)

        if not deck_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No extractable text found in the uploaded file",
            )

        logger.info("Extracted %d characters from %s", len(deck_text), filename)

        result = extract_deal_data(deck_text)

        return TriageResponse(
            status="success",
            filename=filename,
            char_count=len(deck_text),
            data=result,
        )
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
            logger.debug("Cleaned up temp file: %s", tmp_path)