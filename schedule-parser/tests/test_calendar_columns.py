
from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.ocr.engine import OCREngine

from app.detection.calendar_columns import (
    detect_weekday_columns,
    assign_day_to_block,
)


IMAGE_PATH = (
    "dataset/raw/images/"
    "528560125_777765724756524_866849540196552192_n.png"
)


def main():

    pages, _ = load_document(IMAGE_PATH)
    ocr = OCREngine()

    for page in pages:

        processed = preprocess_image(page)
        image = processed["original"]

        result = ocr.extract_text(image)
        text_blocks = result["text_blocks"]

        columns = detect_weekday_columns(text_blocks)

        print("\nDETECTED WEEKDAY COLUMNS")

        for column in columns:
            print(column)

        print("\nOCR BLOCK DAY ASSIGNMENTS")

        for block in text_blocks:
            day = assign_day_to_block(block, columns)

            print(
                f"{day or 'Unassigned':12} | "
                f"{block['text']}"
            )


if __name__ == "__main__":
    main()
