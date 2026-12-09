
from typing import Optional

from schemas import (
    CalendarEvent,
    ClassMeeting,
    ScheduleExtraction,
)


def build_schedule(
    events: list[CalendarEvent],
    institution: Optional[str] = None,
    semester: Optional[str] = None,
    academic_year: Optional[str] = None,
) -> ScheduleExtraction:

    classes = []
    notes = []

    for event in events:

        # Only academic events belong in the class schedule.
        if event.event_type != "class":
            continue

        missing_fields = []

        if not event.day:
            missing_fields.append("weekday")

        if not event.start_time:
            missing_fields.append("start time")

        if not event.end_time:
            missing_fields.append("end time")

        if missing_fields:
            event.needs_review = True

            notes.append(
                f"Incomplete class event: {event.title}. "
                f"Missing {', '.join(missing_fields)}."
            )

            continue

        classes.append(
            ClassMeeting(
                course_name=event.title,
                day=event.day,
                start_time=event.start_time,
                end_time=event.end_time,
                location=event.location,
                confidence=event.confidence,
                needs_review=event.needs_review,
                bounding_box=event.bounding_box,
            )
        )

    return ScheduleExtraction(
        institution=institution,
        semester=semester,
        academic_year=academic_year,
        classes=classes,
        events=events,
        notes=notes,
    )
