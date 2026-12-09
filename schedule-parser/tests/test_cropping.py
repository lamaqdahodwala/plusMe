import cv2

from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.detection.blocks import detect_class_blocks
from app.detection.cropping import crop_event_blocks


IMAGE_PATH = (
    "dataset/raw/images/"
    "528560125_777765724756524_866849540196552192_n.png"
)


def main():
    pages, metadata = load_document(IMAGE_PATH)

    for page_number, page in enumerate(pages, start=1):

        processed = preprocess_image(page)
        image = processed["original"]

        blocks, mask = detect_class_blocks(image)

        cropped_events = crop_event_blocks(
            image,
            blocks,
            padding=8
        )

        print(f"\nPAGE {page_number}")
        print(f"Detected blocks: {len(blocks)}")
        print(f"Successfully cropped: {len(cropped_events)}")

        for event in cropped_events:
            event_id = event["event_id"]
            crop = event["image"]

            output_path = (
                f"dataset/processed/"
                f"event_{page_number}_{event_id}.jpg"
            )

            cv2.imwrite(output_path, crop)

            print(
                f"Event {event_id}: "
                f"{event['bounding_box']} "
                f"-> {output_path}"
            )


if __name__ == "__main__":
    main()