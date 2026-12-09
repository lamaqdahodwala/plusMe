
import cv2
import numpy as np
from PIL import Image


def preprocess_image(image: Image.Image):
    rgb = np.array(image.convert("RGB"))
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

    gray = cv2.cvtColor(
        bgr,
        cv2.COLOR_BGR2GRAY,
    )

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8),
    )

    enhanced = clahe.apply(gray)

    height, width = enhanced.shape

    scale = 1.0

    if width < 1800:
        scale = 1800 / width

        enhanced = cv2.resize(
            enhanced,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_CUBIC,
        )

    # Enlarge the color image using the same scale.
    enlarged_bgr = cv2.resize(
        bgr,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_CUBIC,
    )

    enhanced = cv2.fastNlMeansDenoising(
        enhanced,
        None,
        10,
        7,
        21,
    )

    return {
        "original": bgr,
        "enlarged_bgr": enlarged_bgr,
        "grayscale": gray,
        "enhanced": enhanced,
    }
