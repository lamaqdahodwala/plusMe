import cv2


def crop_event_blocks(image, blocks, padding=8):
    """
    Crop detected event blocks from the original image.

    Args:
        image: Original OpenCV BGR image.
        blocks: Bounding boxes returned by detect_class_blocks().
        padding: Extra pixels around each block.

    Returns:
        A list of dictionaries containing each crop
        and its original bounding box.
    """

    image_height, image_width = image.shape[:2]

    cropped_events = []

    for index, block in enumerate(blocks):

        x = block["x"]
        y = block["y"]
        width = block["width"]
        height = block["height"]

        # Add padding without going outside the image.
        left = max(0, x - padding)
        top = max(0, y - padding)
        right = min(image_width, x + width + padding)
        bottom = min(image_height, y + height + padding)

        crop = image[top:bottom, left:right]

        if crop.size == 0:
            continue

        cropped_events.append({
            "event_id": index + 1,
            "image": crop,
            "bounding_box": {
                "x": x,
                "y": y,
                "width": width,
                "height": height,
            },
        })

    return cropped_events