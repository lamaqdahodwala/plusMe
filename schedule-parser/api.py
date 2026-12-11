
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.pipeline import process_document

app = FastAPI(title="+me Schedule Parser API")


ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/parse")
async def parse_schedule(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload a PDF or image."
        )

    contents = await file.read()

    if not contents:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    if len(contents) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File must be 15 MB or smaller.")

    temp_path = None

    try:
        with NamedTemporaryFile(delete=False, suffix=extension) as temp_file:
            temp_file.write(contents)
            temp_path = Path(temp_file.name)

        result = process_document(str(temp_path))

        return result

    except Exception as error:
        print(f"Schedule parsing failed: {error}")
        raise HTTPException(
            status_code=500,
            detail="Could not parse the uploaded schedule."
        ) from error

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()
