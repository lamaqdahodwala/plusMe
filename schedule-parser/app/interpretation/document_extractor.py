
import os
import base64

from io import BytesIO
from typing import cast

import cv2

from PIL import Image
from dotenv import load_dotenv
from pydantic import SecretStr

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from schemas import DocumentExtraction


load_dotenv()

MODEL_NAME = "openai/gpt-4o-mini"

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError(
        "OPENROUTER_API_KEY is missing from your .env file"
    )


llm = ChatOpenAI(
    model=MODEL_NAME,
    temperature=0,
    max_completion_tokens=2500,
    api_key=SecretStr(api_key),
    base_url="https://openrouter.ai/api/v1",
)

document_llm = llm.with_structured_output(
    DocumentExtraction
)


DOCUMENT_PROMPT = """
You are an intelligent college schedule document extractor.

Your task is to identify ALL schedule-related information
from an entire document.

The document may contain:
- Weekly calendar layouts.
- University registration schedules.
- Traditional tables.
- Personal calendars.
- Online course listings.
- Asynchronous courses.
- Mixed academic and personal schedules.

EXTRACTION RULES:

1. Extract every identifiable schedule item.

2. Do not require an item to be inside a colored box
   or rectangle.

3. Extract course names, course codes, section numbers,
   weekdays, times, locations, and meeting types
   whenever visible.

4. Extract asynchronous courses even when they appear
   in separate sections or outside the calendar grid.

5. Do not assume a course is asynchronous merely
   because it has no meeting time.

6. Preserve incomplete schedule information.
   Never invent missing information.

7. Extract travel, personal activities, and other
   identifiable calendar entries too.

8. Use text positions and visual layout to understand
   relationships between text elements.

9. Preserve recurring meetings as separate items
   when they occur on different days.

10. Ignore unrelated notifications, advertisements,
    and interface elements.

11. Extract institution, semester, and academic year
    when visible.

12. Include the original text and bounding box
    when possible.

13. Assign a confidence score between 0 and 1.

14. Return every identified item using the
    DocumentExtraction schema.

IMPORTANT:
This stage is extraction only.
Do not classify items as class, travel, personal,
or asynchronous.
"""


def image_to_data_url(image):
    buffer = BytesIO()

    if isinstance(image, Image.Image):
        pil_image = image.convert("RGB")
    else:
        pil_image = Image.fromarray(
            cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        )

    pil_image.save(buffer, format="PNG")

    encoded = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return f"data:image/png;base64,{encoded}"


def extract_document(image, ocr_result) -> DocumentExtraction:

    image_url = image_to_data_url(image)

    text_blocks = ocr_result["text_blocks"]

    ocr_text = "\n".join(
        item["text"]
        for item in text_blocks
    )

    prompt = f"""
{DOCUMENT_PROMPT}

FULL DOCUMENT OCR:

{ocr_text if ocr_text else "No text detected."}

Interpret the complete document.
"""

    message = HumanMessage(content=[
        {
            "type": "text",
            "text": prompt,
        },
        {
            "type": "image_url",
            "image_url": {
                "url": image_url,
            },
        },
    ])

    result = cast(
        DocumentExtraction,
        document_llm.invoke([message])
    )

    return result
