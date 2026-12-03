
import cv2
import numpy as np


def detect_class_blocks(image):
    """
    Detect colored schedule blocks using HSV color segmentation.

    Returns bounding boxes in the original image coordinate system.
    """

    # Convert BGR image to HSV.
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Schedule colors are generally more saturated than the background.
    # These thresholds are an initial baseline for this Rutgers image.
    saturation = hsv[:, :, 1]
    value = hsv[:, :, 2]

    mask = cv2.inRange(
        hsv,
        np.array([0, 35, 45], dtype=np.uint8),
        np.array([179, 255, 255], dtype=np.uint8)
    )

    # Exclude low-saturation regions such as gray page background.
    mask[saturation < 35] = 0

    # Remove tiny noise without aggressively joining nearby blocks.
    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT, (3, 3)
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    # Find connected colored regions.
    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    height, width = image.shape[:2]
    blocks = []

    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = cv2.contourArea(contour)

        # Ignore the header/legend and lower page content.
        # These are temporary page-region constraints for this test.
        if y < height * 0.07:
            continue

        if y > height * 0.78:
            continue

        # Initial size filters.
        if w < 100 or h < 65:
            continue

        if area < 5000:
            continue

        # Reject unusually wide regions.
        if w > width * 0.30:
            continue

        blocks.append({
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "center_x": x + w // 2,
            "center_y": y + h // 2,
            "area": int(area),
        })

    blocks.sort(key=lambda block: (block["y"], block["x"]))

    return blocks, mask
