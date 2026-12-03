
import os
from io import BytesIO

import pymupdf
from PIL import Image


SUPPORTED_IMAGES = {".png", ".jpg", ".jpeg", ".webp"}


def load_document(file_path: str):
    """
    Load a PDF or image and return:
    - pages: list of PIL images
    - metadata: document information
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(file_path)

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return load_pdf(file_path)

    if extension in SUPPORTED_IMAGES:
        image = Image.open(file_path).convert("RGB")

        return [image], {
            "file_type": "image",
            "page_count": 1,
            "filename": os.path.basename(file_path),
        }

    raise ValueError(
        f"Unsupported file format: {extension}"
    )


def load_pdf(file_path: str):
    document = pymupdf.open(file_path)

    pages = []

    try:
        for page in document:
            pixmap = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                alpha=False
            )

            image = Image.open(
                BytesIO(pixmap.tobytes("png"))
            ).convert("RGB")

            pages.append(image)

        metadata = {
            "file_type": "pdf",
            "page_count": len(pages),
            "filename": os.path.basename(file_path),
            "pdf_metadata": document.metadata,
            "embedded_text": [
                page.get_text("text")
                for page in document
            ],
        }

    finally:
        document.close()

    return pages, metadata
