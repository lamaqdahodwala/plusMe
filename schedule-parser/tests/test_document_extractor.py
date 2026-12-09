
import json

from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.ocr.engine import OCREngine
from app.interpretation.document_extractor import extract_document


IMAGE_PATH = (
    "dataset/raw/images/"
    "528560125_777765724756524_866849540196552192_n.png"
)


def main():

    # Load the document.
    pages, metadata = load_document(IMAGE_PATH)

    print(f"Loaded {len(pages)} page(s)")

    # Initialize OCR.
    ocr = OCREngine()

    for page_number, page in enumerate(pages, start=1):

        print(f"\nPROCESSING PAGE {page_number}")

        # Preprocess the page.
        processed = preprocess_image(page)

        image = processed["original"]

        # Extract all text from the page.
        ocr_result = ocr.extract_text(image)

        print("\nFULL OCR TEXT AND COORDINATES")

        for item in ocr_result["text_blocks"]:
            print({
                "text": item["text"],
                "bounding_box": item["bounding_box"],
            })

        print(
            f"Detected {len(ocr_result['text_blocks'])} text blocks"
        )

        # Interpret the entire page.
        extraction = extract_document(
            image=image,
            ocr_result=ocr_result,
        )

        # Display extracted information.
        print("\nEXTRACTED DOCUMENT")

        print(
            json.dumps(
                extraction.model_dump(),
                indent=2,
                ensure_ascii=False,
            )
        )

        print("\nSUMMARY")
        print("Extracted items:", len(extraction.items))
        print("Review notes:", extraction.notes)

        print("\nINDIVIDUAL ITEMS")

        for index, item in enumerate(extraction.items, start=1):
            print(f"\nItem {index}:")
            print("Title:", item.title)
            print("Course code:", item.course_code)
            print("Day:", item.day)
            print("Start:", item.start_time)
            print("End:", item.end_time)
            print("Location:", item.location)
            print("Confidence:", item.confidence)
            print("Needs review:", item.needs_review)


if __name__ == "__main__":
    main()
