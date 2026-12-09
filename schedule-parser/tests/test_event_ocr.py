from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.detection.blocks import detect_class_blocks
from app.detection.cropping import crop_event_blocks
from app.ocr.engine import OCREngine


IMAGE_PATH = (
    "dataset/raw/images/"
    "528560125_777765724756524_866849540196552192_n.png"
)


def main():
    # Initialize OCR once, not once per event.
    ocr = OCREngine()

    pages, metadata = load_document(IMAGE_PATH)

    for page_number, page in enumerate(pages, start=1):
        processed = preprocess_image(page)
        image = processed["original"]

        blocks, mask = detect_class_blocks(image)
        cropped_events = crop_event_blocks(image, blocks)

        print(f"\nPAGE {page_number}")
        print(f"Processing {len(cropped_events)} event crops...")

        for event in cropped_events:
            result = ocr.extract_text(event["image"])

            print(f"\n--- EVENT {event['event_id']} ---")

            text_blocks = result["text_blocks"]

            if not text_blocks:
                print("No text detected.")
                continue

            for text_block in text_blocks:
                print(
                    f"Text: {text_block['text']} | "
                    f"Confidence: {text_block['confidence']:.2f}"
                )


if __name__ == "__main__":
    main()