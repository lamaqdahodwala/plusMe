
from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.ocr.engine import OCREngine


IMAGE_PATH = "dataset/raw/images/528464486_2230179910728259_2637737970973841255_n.jpg"


def main():

    pages, metadata = load_document(IMAGE_PATH)

    print("Document metadata:")
    print(metadata)

    ocr = OCREngine()

    for page_number, page in enumerate(pages, start=1):

        processed = preprocess_image(page)

        result = ocr.extract_text(
            processed["enhanced"]
        )

        print(f"\nPAGE {page_number}")

        for block in result["text_blocks"]:
            print(
                block["text"],
                "| Confidence:",
                round(block["confidence"], 3),
                "| Position:",
                block["bounding_box"]
            )


if __name__ == "__main__":
    main()
