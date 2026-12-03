
from rapidocr_onnxruntime import RapidOCR


class OCREngine:

    def __init__(self):
        self.engine = RapidOCR()

    def extract_text(self, image):
        """
        Extract text, bounding boxes, and confidence
        scores from an image.
        """

        result, elapsed = self.engine(image)

        extracted = []

        if result:
            for item in result:
                box, text, confidence = item

                extracted.append({
                    "text": text,
                    "confidence": float(confidence),
                    "bounding_box": [
                        [float(point[0]), float(point[1])]
                        for point in box
                    ],
                })

        return {
            "text_blocks": extracted,
            "processing_time": elapsed,
        }
