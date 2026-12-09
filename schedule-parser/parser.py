
import os
import re
import base64
import mimetypes
from io import BytesIO

import pymupdf
from PIL import Image

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from schemas import (
    ClassMeeting,
    ScheduleExtraction,
    DayExtraction,
    ScheduleSupplement,
)

load_dotenv()

MODEL_NAME = "openai/gpt-4o-mini"

llm = ChatOpenAI(
    model=MODEL_NAME,
    temperature=0,
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

day_llm = llm.with_structured_output(DayExtraction)
supplement_llm = llm.with_structured_output(ScheduleSupplement)


# These are normalized horizontal coordinates.
# They are calibrated for the supplied Rutgers screenshot.
# Adjust them if your calendar layout differs.
DAY_COLUMNS = [
    ("Monday", 0.095, 0.255),
    ("Tuesday", 0.255, 0.410),
    ("Wednesday", 0.410, 0.560),
    ("Thursday", 0.560, 0.710),
    ("Friday", 0.710, 0.870),
]

# Time axis and calendar grid vertical boundaries.
GRID_TOP = 0.020
GRID_BOTTOM = 0.850

# Left-side time labels, included in every crop.
TIME_AXIS_LEFT = 0.025
TIME_AXIS_RIGHT = 0.095


DAY_PROMPT = """
You are extracting class meetings from ONE weekday column
of a college weekly calendar.

The weekday for this image is: {day}

IMPORTANT:
The supplied weekday is authoritative.
Every class extracted from this image MUST have day="{day}".

RULES:

1. Extract every individual colored calendar block.
2. Do not combine separate blocks.
3. Do not assume a course repeats on other days.
4. Read the start and end times printed inside each block.
5. Use the vertical time axis to verify the printed times.
6. Convert times into 24-hour HH:MM format.
7. Extract the course name.
8. Extract only the three-part subject/course code,
   such as 01:160:159.
9. Put the section number in section_number when visible.
10. Put the five-digit index number in index_number
    when visible.
11. Do not include section or index numbers in course_code.
12. Extract campus location when visible.
13. Do not confuse classroom numbers, credits, or
    section numbers with meeting times.
14. Do not invent missing information.
15. If a block is difficult to read, include a note.
16. Return every visible meeting separately.

The image includes the time-axis labels beside the
weekday column. Use them to help interpret the schedule.

Do not extract courses from other weekdays.
"""


SUPPLEMENT_PROMPT = """
Inspect this full academic schedule.

Extract only:
- Institution, if visible.
- Semester, if visible.
- Academic year, if visible.
- Courses listed outside the weekly calendar grid
  as asynchronous, online, or by arrangement.

Do not extract timed calendar meetings here.
Do not invent missing information.
"""


def image_to_data_url(image_bytes, mime_type):
    encoded = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{encoded}"


def load_pages(file_path):
    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        document = pymupdf.open(file_path)

        if len(document) > 12:
            document.close()
            raise ValueError(
                "PDF has more than 12 pages. Split it into smaller files."
            )

        pages = []

        for page in document:
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                alpha=False
            )
            pages.append(
                Image.open(BytesIO(pix.tobytes("png"))).convert("RGB")
            )

        document.close()
        return pages

    if extension in [".png", ".jpg", ".jpeg"]:
        return [Image.open(file_path).convert("RGB")]

    raise ValueError(f"Unsupported file format: {extension}")


def crop_weekday(image, day, left_ratio, right_ratio):
    width, height = image.size

    top = int(height * GRID_TOP)
    bottom = int(height * GRID_BOTTOM)

    column_left = int(width * left_ratio)
    column_right = int(width * right_ratio)

    axis_left = int(width * TIME_AXIS_LEFT)
    axis_right = int(width * TIME_AXIS_RIGHT)

    # Stitch the time-axis labels beside the selected weekday.
    axis = image.crop((
        axis_left,
        top,
        axis_right,
        bottom
    ))

    column = image.crop((
        column_left,
        top,
        column_right,
        bottom
    ))

    result = Image.new(
        "RGB",
        (axis.width + column.width, axis.height),
        "white"
    )

    result.paste(axis, (0, 0))
    result.paste(column, (axis.width, 0))

    # Upscale for better text recognition.
    result = result.resize(
        (result.width * 2, result.height * 2),
        Image.Resampling.LANCZOS
    )

    return result

def crop_detected_block(image, block, padding=8):
    x = block["x"]
    y = block["y"]
    w = block["width"]
    h = block["height"]

    left = max(0, x - padding)
    top = max(0, y - padding)

    right = min(image.width, x + w + padding)
    bottom = min(image.height, y + h + padding)

    return image.crop((left, top, right, bottom))

def normalize_course_code(meeting):
    """
    Convert a combined code such as:
    01:160:159:05:09159

    Into:
    course_code = 01:160:159
    section_number = 05
    index_number = 09159
    """

    values = [
        meeting.course_code,
        meeting.section_number,
        meeting.index_number,
    ]

    raw = ":".join(
        str(value).strip()
        for value in values
        if value
    )

    match = re.search(
        r"(\d{2}:\d{3}:\d{3})(?::(\d{2}))?(?::(\d{5}))?",
        raw
    )

    if match:
        meeting.course_code = match.group(1)

        if match.group(2):
            meeting.section_number = match.group(2)

        if match.group(3):
            meeting.index_number = match.group(3)

    return meeting


def parse_day(image, day):
    buffer = BytesIO()
    image.save(buffer, format="PNG")

    image_url = image_to_data_url(
        buffer.getvalue(),
        "image/png"
    )

    prompt = DAY_PROMPT.format(day=day)

    message = HumanMessage(content=[
        {
            "type": "text",
            "text": prompt
        },
        {
            "type": "image_url",
            "image_url": {
                "url": image_url
            }
        }
    ])

    result = day_llm.invoke([message])

    meetings = []

    for meeting in result.classes:
        # Do not trust the model to determine the weekday.
        meeting.day = day

        normalize_course_code(meeting)
        meetings.append(meeting)

    return meetings, result.notes


def parse_supplement(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")

    image_url = image_to_data_url(
        buffer.getvalue(),
        "image/png"
    )

    message = HumanMessage(content=[
        {
            "type": "text",
            "text": SUPPLEMENT_PROMPT
        },
        {
            "type": "image_url",
            "image_url": {
                "url": image_url
            }
        }
    ])

    return supplement_llm.invoke([message])


def extract_schedule(file_path):
    pages = load_pages(file_path)

    all_classes = []
    all_notes = []
    supplements = []

    for page_number, page in enumerate(pages, start=1):
        print(f"Processing page {page_number}...")

        # Parse the five weekday columns separately.
        for day, left, right in DAY_COLUMNS:
            print(f"  Parsing {day}...")

            crop = crop_weekday(
                page,
                day,
                left,
                right
            )

            meetings, notes = parse_day(crop, day)

            all_classes.extend(meetings)
            all_notes.extend(
                [f"{day}: {note}" for note in notes]
            )

        # Read asynchronous courses and metadata separately.
        print("  Parsing additional schedule information...")

        supplement = parse_supplement(page)
        supplements.append(supplement)

    first_supplement = supplements[0]

    asynchronous_courses = []
    for supplement in supplements:
        asynchronous_courses.extend(
            supplement.asynchronous_courses
        )

    # Remove duplicate asynchronous course entries.
    asynchronous_courses = list(dict.fromkeys(
        asynchronous_courses
    ))

    return ScheduleExtraction(
        institution=first_supplement.institution,
        semester=first_supplement.semester,
        academic_year=first_supplement.academic_year,
        classes=all_classes,
        asynchronous_courses=asynchronous_courses,
        notes=all_notes,
    )
