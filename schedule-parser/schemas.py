from typing import Optional, Literal
from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float


class ClassMeeting(BaseModel):
    course_name: str
    course_code: Optional[str] = None
    section_number: Optional[str] = None
    index_number: Optional[str] = None

    day: Literal[
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    start_time: str
    end_time: str

    location: Optional[str] = None
    meeting_type: Optional[str] = None

    confidence: float = Field(ge=0, le=1)

    needs_review: bool = False
    bounding_box: Optional[BoundingBox] = None


class ScheduleExtraction(BaseModel):
    institution: Optional[str] = None
    semester: Optional[str] = None
    academic_year: Optional[str] = None

    classes: list[ClassMeeting]

    asynchronous_courses: list[str] = Field(
        default_factory=list
    )

    notes: list[str] = Field(
        default_factory=list
    )