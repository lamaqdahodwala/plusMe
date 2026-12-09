import os
import base64
from io import BytesIO
import cv2
from pydantic import SecretStr
from typing import cast

from PIL import Image
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from schemas import CalendarEvent, BoundingBox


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
    api_key=SecretStr(api_key),
    base_url="https://openrouter.ai/api/v1",
)

event_llm = llm.with_structured_output(CalendarEvent)


EVENT_PROMPT = """
You are an intelligent college calendar event extractor.

Your task is to interpret ONE calendar event using:
1. Its cropped image.
2. OCR text extracted from the image.
3. Its position within the original calendar.

Extract the event information and classify it.

EVENT CLASSIFICATIONS:

- class:
  A scheduled academic course, lecture, lab, or recitation.

- travel:
  Transportation between locations, including buses,
  campus shuttles, trains, walking, and other travel.

- personal:
  Clubs, hobbies, appointments, reminders, and personal
  activities that are not academic class meetings.

- unknown:
  Use when the event cannot be confidently classified.

IMPORTANT RULES:

1. Read the event title from the image.
2. Extract the start and end times when visible.
3. Extract the location when visible.
4. Use the OCR text as supporting evidence, not as
   unquestionable truth.
5. Use the image to resolve OCR mistakes when possible.
6. A transportation label such as Bus or LX is travel,
   even when no location is shown.
7. A course title combined with a classroom location
   is strong evidence of a class.
8. Student clubs and extracurricular activities are
   personal events, not classes.
9. Do not classify an event as a class merely because
   it occurs on a college campus.
10. Do not invent missing times, titles, or locations.
11. If the event is ambiguous, use unknown and set
    needs_review to true.
12. Return exactly one event.
13. Preserve the supplied weekday if one is provided.

The event's original bounding box is included as context.
It describes where the crop appeared in the full calendar.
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

def extract_event(event_crop, ocr_result, bounding_box, day=None) -> CalendarEvent:

    image_url = image_to_data_url(event_crop)

    ocr_text = "\n".join(
        item["text"]
        for item in ocr_result["text_blocks"]
    )

    prompt = f"""
    {EVENT_PROMPT}

    OCR TEXT:
    {ocr_text if ocr_text else "No text detected."}

    WEEKDAY:
    {day if day else "Not provided."}

    ORIGINAL BOUNDING BOX:
    {bounding_box}

    Return the interpreted event.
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

    result = cast(CalendarEvent, event_llm.invoke([message]))

    if day:
        result.day = day

    result.bounding_box = BoundingBox(**bounding_box)

    # Flag incomplete class meetings for review.
    if result.event_type == "class":
        if not result.start_time or not result.end_time:
            result.needs_review = True

    return result 