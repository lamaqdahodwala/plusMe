
from PIL import Image
import pytest

from app.ingestion.loaders import load_document


def test_load_png(tmp_path):
    image_path = tmp_path / "schedule.png"

    Image.new("RGB", (800, 600)).save(image_path)

    pages, metadata = load_document(str(image_path))

    assert len(pages) == 1
    assert pages[0].size == (800, 600)
    assert metadata["file_type"] == "image"


def test_load_jpg(tmp_path):
    image_path = tmp_path / "schedule.jpg"

    Image.new("RGB", (800, 600)).save(image_path)

    pages, metadata = load_document(str(image_path))

    assert len(pages) == 1
    assert metadata["file_type"] == "image"


def test_load_pdf(tmp_path):
    import pymupdf

    pdf_path = tmp_path / "WebReg _ View _ Print Schedule Fall 2026.pdf"

    document = pymupdf.open()
    document.new_page()
    document.new_page()
    document.save(pdf_path)
    document.close()

    pages, metadata = load_document(str(pdf_path))

    assert len(pages) == 2
    assert metadata["file_type"] == "pdf"
    assert metadata["page_count"] == 2


def test_unsupported_file(tmp_path):
    file_path = tmp_path / "schedule.txt"
    file_path.write_text("Not a schedule")

    with pytest.raises(ValueError):
        load_document(str(file_path))


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        load_document("does_not_exist.png")
