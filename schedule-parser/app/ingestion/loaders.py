
import os
from io import BytesIO

import pymupdf
from PIL import Image, UnidentifiedImageError


SUPPORTED_IMAGES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
}


def load_document(file_path: str):
    """
    Load a PDF or image document.

    Returns:
        pages: List of PIL RGB images.
        metadata: Document metadata.
    """

    if not os.path.isfile(file_path):
        raise FileNotFoundError(file_path)

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return load_pdf(file_path)

    if extension in SUPPORTED_IMAGES:
        try:
            with Image.open(file_path) as source:
                image = source.convert("RGB")

        except (UnidentifiedImageError, OSError) as error:
            raise ValueError(
                f"Unable to read image: {file_path}"
            ) from error

        return [image], {
            "file_type": "image",
            "page_count": 1,
            "filename": os.path.basename(file_path),
            "image_format": extension.lstrip("."),
            "image_width": image.width,
            "image_height": image.height,
            "embedded_text": [],
        }

    raise ValueError(
        f"Unsupported file format: {extension}"
    )


def load_pdf(file_path: str):
    """
    Render PDF pages into images and extract embedded text.
    """

    document = pymupdf.open(file_path)

    pages = []
    embedded_text = []
    embedded_words = []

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

            embedded_text.append(
                page.get_text("text")
            )

            embedded_words.append(
                page.get_text("words")
            )

        metadata = {
            "file_type": "pdf",
            "page_count": len(pages),
            "filename": os.path.basename(file_path),
            "pdf_metadata": document.metadata,
            "embedded_text": embedded_text,
            "embedded_words": embedded_words,
            "page_dimensions": [
                {
                    "width": page.width,
                    "height": page.height,
                }
                for page in pages
            ],
        }

    finally:
        document.close()

    return pages, metadata
