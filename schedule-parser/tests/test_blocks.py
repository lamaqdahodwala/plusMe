
import cv2
import numpy as np

from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.detection.blocks import detect_class_blocks


IMAGE_PATH = (
    "dataset/raw/images/"
    "528464486_2230179910728259_2637737970973841255_n.jpg"
)


def main():
    pages, metadata = load_document(IMAGE_PATH)

    for page_number, page in enumerate(pages, start=1):

        # Preprocess the page.
        processed = preprocess_image(page)

        # Use the original image for color detection.
        image = processed["original"]

        blocks, mask = detect_class_blocks(image)

        output = image.copy()

        print(f"\nPAGE {page_number}")
        print(f"Detected {len(blocks)} possible class blocks")

        for index, block in enumerate(blocks, start=1):
            x = block["x"]
            y = block["y"]
            w = block["width"]
            h = block["height"]

            print(f"Block {index}: {block}")

            cv2.rectangle(
                output,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                3
            )

            cv2.putText(
                output,
                str(index),
                (x, max(20, y - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

        cv2.imwrite(
            f"dataset/processed/blocks_page_{page_number}.jpg",
            output
        )

        cv2.imwrite(
            f"dataset/processed/class_block_mask_{page_number}.png",
            mask
        )

        print("Saved detection images.")


if __name__ == "__main__":
    main()
