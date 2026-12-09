
import cv2
import numpy as np



def detect_event_regions(image):
    """
    Detect visually distinct colored event regions.
    """

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    saturation = hsv[:, :, 1]
    value = hsv[:, :, 2]

    mask = np.where(
        (saturation > 45) & (value > 65),
        255,
        0,
    ).astype(np.uint8)

    # Do not merge neighboring colored regions.
    # Preserve the original event boundaries.

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    regions = []

    for contour in contours:

        x, y, width, height = cv2.boundingRect(contour)

        area = width * height

        if width < 50 or height < 15:
            continue

        if area < 1000:
            continue

        regions.append({
            "x": float(x),
            "y": float(y),
            "width": float(width),
            "height": float(height),
            "area": float(area),
        })

    regions.sort(
        key=lambda region: (
            region["y"],
            region["x"],
        )
    )

    return regions, mask



def get_ocr_box(block):
    """
    Convert an OCR polygon into a rectangle.
    """

    points = block["bounding_box"]

    xs = [point[0] for point in points]
    ys = [point[1] for point in points]

    return {
        "x": min(xs),
        "y": min(ys),
        "width": max(xs) - min(xs),
        "height": max(ys) - min(ys),
    }


def intersection_area(box_a, box_b):
    """
    Calculate the overlapping area of two rectangles.
    """

    left = max(box_a["x"], box_b["x"])
    top = max(box_a["y"], box_b["y"])

    right = min(
        box_a["x"] + box_a["width"],
        box_b["x"] + box_b["width"],
    )

    bottom = min(
        box_a["y"] + box_a["height"],
        box_b["y"] + box_b["height"],
    )

    width = max(0, right - left)
    height = max(0, bottom - top)

    return width * height


def assign_text_to_regions(regions, text_blocks):
    """
    Associate OCR blocks with detected event regions.

    A text block is assigned to the region containing
    the largest proportion of its area.

    Text outside detected regions remains unassigned.
    """

    results = []

    for region in regions:

        results.append({
            **region,
            "text_blocks": [],
        })

    for block in text_blocks:

        text_box = get_ocr_box(block)

        text_area = (
            text_box["width"] * text_box["height"]
        )

        if text_area <= 0:
            continue

        best_index = None
        best_overlap = 0.0

        for index, region in enumerate(results):

            overlap = intersection_area(
                text_box,
                region,
            )

            overlap_ratio = overlap / text_area

            if overlap_ratio > best_overlap:
                best_overlap = overlap_ratio
                best_index = index

        if best_index is not None and best_overlap >= 0.5:

            results[best_index]["text_blocks"].append(
                block
            )

    return results


def build_event_candidates(regions, weekday_columns):
    """
    Convert detected visual regions into structured
    event candidates.

    Each candidate preserves its original coordinates,
    weekday assignment, and associated OCR text.

    These are candidates, not yet classified events.
    """

    candidates = []

    for region in regions:

        center_x = (
            region["x"] + region["width"] / 2
        )

        if not weekday_columns:
            day = None
        else:
            nearest = min(
                weekday_columns,
                key=lambda column: abs(
                    column["center_x"] - center_x
                ),
            )

            distances = [
                weekday_columns[i + 1]["center_x"]
                - weekday_columns[i]["center_x"]
                for i in range(len(weekday_columns) - 1)
            ]

            max_distance = (
                min(distances) / 2
                if distances else 100
            )

            day = (
                nearest["day"]
                if abs(nearest["center_x"] - center_x)
                <= max_distance
                else None
            )

        blocks = sorted(
            region["text_blocks"],
            key=lambda block: (
                get_ocr_box(block)["y"],
                get_ocr_box(block)["x"],
            ),
        )

        raw_text = "\n".join(
            block["text"]
            for block in blocks
        )

        candidates.append({
            "title": None,
            "day": day,
            "raw_text": raw_text,
            "bounding_box": {
                "x": region["x"],
                "y": region["y"],
                "width": region["width"],
                "height": region["height"],
            },
            "text_blocks": blocks,
        })

    return candidates
