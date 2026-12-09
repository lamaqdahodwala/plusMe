
import cv2
import numpy as np


def detect_class_blocks(image):
    """
    Detect potential schedule blocks using color segmentation.

    Detection is intentionally permissive:
    OCR clarity and strict block dimensions should not determine
    whether a candidate is retained.

    Returns:
        blocks: List of candidate bounding boxes.
        mask: Binary color segmentation mask.
    """

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    saturation = hsv[:, :, 1]
    value = hsv[:, :, 2]

    # Include lighter and less saturated schedule colors.
    lower = np.array([0, 25, 35], dtype=np.uint8)
    upper = np.array([179, 255, 255], dtype=np.uint8)

    mask = cv2.inRange(hsv, lower, upper)

    # Explicitly exclude pixels that are too gray or too dark.
    mask[saturation < 25] = 0
    mask[value < 35] = 0

    # Find colored regions without aggressively modifying them.
    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    blocks = []

    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = cv2.contourArea(contour)

        # Only discard extremely small noise.
        if w < 20 or h < 15:
            continue

        if area < 100:
            continue

        bounding_area = w * h
        fill_ratio = area / bounding_area if bounding_area else 0

        # Measure the average saturation in this region.
        region_saturation = saturation[y:y+h, x:x+w]
        average_saturation = float(np.mean(region_saturation))

        blocks.append({
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "center_x": x + w // 2,
            "center_y": y + h // 2,
            "area": int(area),
            "fill_ratio": round(float(fill_ratio), 3),
            "average_saturation": round(average_saturation, 2),
        })

    blocks.sort(key=lambda block: (block["y"], block["x"]))

    return blocks, mask
