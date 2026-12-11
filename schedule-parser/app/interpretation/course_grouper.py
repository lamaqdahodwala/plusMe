
import re
from collections import defaultdict


DAY_ORDER = {
    "Monday": 0,
    "Tuesday": 1,
    "Wednesday": 2,
    "Thursday": 3,
    "Friday": 4,
    "Saturday": 5,
    "Sunday": 6,
}


def normalize_key(value):
    """
    Normalize text for matching course names and locations.

    Ignores capitalization, punctuation, and extra spaces.
    """
    if not value:
        return ""

    value = str(value).lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)

    return " ".join(value.split())


def group_courses(events):
    groups = defaultdict(list)

    for event in events:
        # Only group events classified as classes.
        if event.get("event_type") != "class":
            continue

        title = event.get("title")
        location = event.get("location")

        if not title:
            continue

        key = (
            normalize_key(title),
            normalize_key(location),
        )

        groups[key].append(event)

    courses = []

    for key, course_events in groups.items():
        first_event = course_events[0]

        meetings = []

        for event in course_events:
            meetings.append({
                "day": event.get("day"),
                "start_time": event.get("start_time"),
                "end_time": event.get("end_time"),
                "bounding_box": event.get("bounding_box"),
                "needs_review": event.get("needs_review", False),
                "confidence": event.get("classification_confidence", 0.0),
            })

        meetings.sort(
            key=lambda meeting: DAY_ORDER.get(
                meeting["day"], 99
            )
        )

        courses.append({
            "course_name": first_event.get("title"),
            "location": first_event.get("location"),
            "meetings": meetings,
            "meeting_count": len(meetings),
        })

    return courses
