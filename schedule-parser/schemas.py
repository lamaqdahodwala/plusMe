
from typing import Optional, Literal

from pydantic import BaseModel, Field


Weekday = Literal[
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float


# --------------------------------------------------
# UNIVERSAL DOCUMENT EXTRACTION
# --------------------------------------------------

class ExtractedItem(BaseModel):
    """
    Represents any schedule-related information
    extracted from a document, before classification.
    """

    title: str

    course_code: Optional[str] = None
    section_number: Optional[str] = None

    day: Optional[Weekday] = None

    start_time: Optional[str] = None
    end_time: Optional[str] = None

    location: Optional[str] = None
    meeting_type: Optional[str] = None

    raw_text: Optional[str] = None

    confidence: float = Field(
        default=0.0,
        ge=0,
        le=1,
    )

    needs_review: bool = False

    bounding_box: Optional[BoundingBox] = None


class DocumentExtraction(BaseModel):
    """
    Raw structured information extracted from
    an entire schedule document.

    Items have not yet been classified.
    """

    institution: Optional[str] = None
    semester: Optional[str] = None
    academic_year: Optional[str] = None

    items: list[ExtractedItem] = Field(
        default_factory=list
    )

    notes: list[str] = Field(
        default_factory=list
    )


# --------------------------------------------------
# CLASSIFIED SCHEDULE MODELS
# --------------------------------------------------

class ClassMeeting(BaseModel):
    course_name: str

    course_code: Optional[str] = None
    section_number: Optional[str] = None
    index_number: Optional[str] = None

    day: Weekday

    start_time: str
    end_time: str

    location: Optional[str] = None
    meeting_type: Optional[str] = None

    confidence: float = Field(
        ge=0,
        le=1,
    )

    needs_review: bool = False

    bounding_box: Optional[BoundingBox] = None


class CalendarEvent(BaseModel):
    """
    Represents a classified calendar event.
    """

    title: str

    day: Optional[Weekday] = None

    start_time: Optional[str] = None
    end_time: Optional[str] = None

    location: Optional[str] = None

    event_type: Literal[
        "class",
        "asynchronous",
        "travel",
        "personal",
        "unknown",
    ] = "unknown"

    confidence: float = Field(
        default=0.0,
        ge=0,
        le=1,
    )

    needs_review: bool = False

    bounding_box: Optional[BoundingBox] = None

    raw_text: Optional[str] = None


# --------------------------------------------------
# FINAL SCHEDULE
# --------------------------------------------------

class ScheduleExtraction(BaseModel):
    institution: Optional[str] = None
    semester: Optional[str] = None
    academic_year: Optional[str] = None

    classes: list[ClassMeeting] = Field(
        default_factory=list
    )

    events: list[CalendarEvent] = Field(
        default_factory=list
    )

    asynchronous_courses: list[str] = Field(
        default_factory=list
    )

    notes: list[str] = Field(
        default_factory=list
    )


# --------------------------------------------------
# LEGACY RUTGERS PARSER MODELS
# --------------------------------------------------

class DayExtraction(BaseModel):
    classes: list[ClassMeeting] = Field(
        default_factory=list
    )

    notes: list[str] = Field(
        default_factory=list
    )


class ScheduleSupplement(BaseModel):
    institution: Optional[str] = None
    semester: Optional[str] = None
    academic_year: Optional[str] = None

    asynchronous_courses: list[str] = Field(
        default_factory=list
    )
