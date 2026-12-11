
from schemas import (
    ScheduleExtraction,
    Course,
    ClassMeeting,
    CalendarEvent,
)


def build_schedule(
    events,
    grouped_courses,
    metadata=None,
    document_classification=None,
):
    """
    Convert extracted events and grouped courses
    into a validated ScheduleExtraction object.

    Complete class meetings become ClassMeeting objects.
    Incomplete classes remain reviewable CalendarEvents.
    Non-class activities become CalendarEvents.
    """

    metadata = metadata or {}
    document_classification = document_classification or {}

    courses = []
    calendar_events = []
    notes = []

    # --------------------------------------------------
    # 1. Build grouped courses
    # --------------------------------------------------

    for grouped_course in grouped_courses:

        meetings = []

        for meeting in grouped_course.get("meetings", []):

            # ClassMeeting requires a valid day and both times.
            if not all([
                meeting.get("day"),
                meeting.get("start_time"),
                meeting.get("end_time"),
            ]):
                continue

            meetings.append(
                ClassMeeting(
                    course_name=grouped_course["course_name"],
                    course_code=grouped_course.get("course_code"),
                    section_number=grouped_course.get("section_number"),
                    index_number=grouped_course.get("index_number"),
                    day=meeting["day"],
                    start_time=meeting["start_time"],
                    end_time=meeting["end_time"],
                    location=meeting.get("location") or grouped_course.get("location"),
                    confidence=meeting.get("confidence", 0.0),
                    needs_review=meeting.get("needs_review", False),
                    bounding_box=meeting.get("bounding_box"),
                )
            )

        if meetings:
            courses.append(
                Course(
                    course_name=grouped_course["course_name"],
                    course_code=grouped_course.get("course_code"),
                    section_number=grouped_course.get("section_number"),
                    index_number=grouped_course.get("index_number"),
                    location=grouped_course.get("location"),
                    meetings=meetings,
                    meeting_count=len(meetings),
                )
            )

    # --------------------------------------------------
    # 2. Build general calendar events
    # --------------------------------------------------

    for event in events:

        event_type = event.get("event_type", "unknown")

        # Complete class meetings are already represented
        # inside grouped courses.
        if event_type == "class":
            if all([
                event.get("day"),
                event.get("start_time"),
                event.get("end_time"),
            ]):
                continue

        calendar_events.append(
            CalendarEvent(
                title=event.get("title") or "Untitled event",
                day=event.get("day"),
                start_time=event.get("start_time"),
                end_time=event.get("end_time"),
                location=event.get("location"),
                event_type=event_type,
                confidence=event.get(
                    "classification_confidence",
                    0.0,
                ),
                needs_review=(
                    event.get("needs_review", False)
                    or (
                        event_type == "class"
                        and not all([
                            event.get("day"),
                            event.get("start_time"),
                            event.get("end_time"),
                        ])
                    )
                ),
                bounding_box=event.get("bounding_box"),
                raw_text=event.get("raw_text"),
                classification_reason=event.get(
                    "classification_reason"
                ),
                is_recurring=event.get("is_recurring", False),
                recurrence_days=event.get(
                    "recurrence_days",
                    [],
                ),
            )
        )

    # --------------------------------------------------
    # 3. Collect extraction notes
    # --------------------------------------------------

    if not courses:
        notes.append("No complete class courses were extracted.")

    incomplete_classes = [
        event for event in events
        if event.get("event_type") == "class"
        and not all([
            event.get("day"),
            event.get("start_time"),
            event.get("end_time"),
        ])
    ]

    if incomplete_classes:
        notes.append(
            f"{len(incomplete_classes)} incomplete class event(s) "
            "were preserved for review."
        )

    # --------------------------------------------------
    # 4. Build final schedule
    # --------------------------------------------------

    return ScheduleExtraction(
        institution=metadata.get("institution"),
        semester=metadata.get("semester"),
        academic_year=metadata.get("academic_year"),
        courses=courses,
        events=calendar_events,
        notes=notes,
    )
