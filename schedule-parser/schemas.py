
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


EventType = Literal[
    "class",
    "asynchronous",
    "travel",
    "personal",
    "extracurricular",
    "unknown",
]


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float


# UNIVERSAL DOCUMENT EXTRACTION

class ExtractedItem(BaseModel):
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
    institution: Optional[str] = None
    semester: Optional[str] = None
    academic_year: Optional[str] = None

    items: list[ExtractedItem] = Field(
        default_factory=list
    )

    notes: list[str] = Field(
        default_factory=list
    )


# CLASS MEETING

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
        default=0.0,
        ge=0,
        le=1,
    )

    needs_review: bool = False

    bounding_box: Optional[BoundingBox] = None


# GROUPED COURSE

class Course(BaseModel):
    course_name: str

    course_code: Optional[str] = None
    section_number: Optional[str] = None
    index_number: Optional[str] = None

    location: Optional[str] = None

    meetings: list[ClassMeeting] = Field(
        default_factory=list
    )

    meeting_count: int = Field(
        default=0,
        ge=0,
    )


# GENERAL CALENDAR EVENT

class CalendarEvent(BaseModel):
    title: str

    day: Optional[Weekday] = None

    start_time: Optional[str] = None
    end_time: Optional[str] = None

    location: Optional[str] = None

    event_type: EventType = "unknown"

    confidence: float = Field(
        default=0.0,
        ge=0,
        le=1,
    )

    needs_review: bool = False

    bounding_box: Optional[BoundingBox] = None

    raw_text: Optional[str] = None

    classification_reason: Optional[str] = None

    is_recurring: bool = False

    recurrence_days: list[Weekday] = Field(
        default_factory=list
    )


# FINAL SCHEDULE

class ScheduleExtraction(BaseModel):
    institution: Optional[str] = None
    semester: Optional[str] = None
    academic_year: Optional[str] = None

    courses: list[Course] = Field(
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

    # Legacy compatibility.
    # New pipeline code should use courses.
    classes: list[ClassMeeting] = Field(
        default_factory=list
    )


# LEGACY RUTGERS PARSER MODELS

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
