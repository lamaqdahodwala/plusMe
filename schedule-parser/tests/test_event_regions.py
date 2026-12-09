
import cv2

from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.ocr.engine import OCREngine

from app.detection.event_regions import (
    detect_event_regions,
    assign_text_to_regions,
    build_event_candidates,
)

from app.detection.calendar_columns import (
    detect_weekday_columns,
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

        ocr_result = ocr.extract_text(image)

        regions, mask = detect_event_regions(image)

        grouped = assign_text_to_regions(
            regions,
            ocr_result["text_blocks"],
        )
        
        columns = detect_weekday_columns(
            ocr_result["text_blocks"]
        )

        candidates = build_event_candidates(
            grouped,
            columns,
        )

        print("\nSTRUCTURED EVENT CANDIDATES")

        for index, candidate in enumerate(candidates, start=1):

            print(f"\nCANDIDATE {index}")

            print("Day:", candidate["day"])
            print("Text:", candidate["raw_text"])
            print("Bounding box:", candidate["bounding_box"])

        print("\nDETECTED EVENT REGIONS")
        print("Total:", len(grouped))

        for index, region in enumerate(grouped, start=1):

            print(f"\nREGION {index}")

            print({
                "x": region["x"],
                "y": region["y"],
                "width": region["width"],
                "height": region["height"],
            })

            print("TEXT:")

            for block in region["text_blocks"]:
                print("-", block["text"])

        cv2.imwrite(
            "dataset/processed/event_region_mask.png",
            mask,
        )


if __name__ == "__main__":
    main()
