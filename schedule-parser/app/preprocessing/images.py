
import cv2
import numpy as np
from PIL import Image


def preprocess_image(image: Image.Image):
    """
    Prepare an image for OCR while preserving
    the original image for visual layout detection.
    """

    rgb = np.array(image.convert("RGB"))

    # Convert to OpenCV format.
    bgr = cv2.cvtColor(
        rgb,
        cv2.COLOR_RGB2BGR
    )

    gray = cv2.cvtColor(
        bgr,
        cv2.COLOR_BGR2GRAY
    )

    # Improve contrast.
    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(gray)

    # Upscale small screenshots.
    height, width = enhanced.shape

    if width < 1800:
        scale = 1800 / width

        enhanced = cv2.resize(
            enhanced,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_CUBIC
        )

    # Reduce minor image noise.
    enhanced = cv2.fastNlMeansDenoising(
        enhanced,
        None,
        10,
        7,
        21
    )

    return {
        "original": bgr,
        "grayscale": gray,
        "enhanced": enhanced,
    }
