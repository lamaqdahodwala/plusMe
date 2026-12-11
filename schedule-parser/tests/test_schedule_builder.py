import pytest

from app.interpretation.schedule_builder import build_schedule


def test_complete_class_becomes_course():
    events = [
        {
            "title": "Introduction to Finance",
            "day": "Monday",
            "start_time": "10:00am",
            "end_time": "11:20am",
            "event_type": "class",
            "classification_confidence": 0.9,
        }
    ]

    grouped_courses = [
        {
            "course_name": "Introduction to Finance",
            "location": "Business School",
            "meetings": [
                {
                    "day": "Monday",
                    "start_time": "10:00am",
                    "end_time": "11:20am",
                    "confidence": 0.9,
                }
            ],
        }
    ]

    schedule = build_schedule(events, grouped_courses)

    assert len(schedule.courses) == 1
    assert schedule.courses[0].course_name == "Introduction to Finance"
    assert schedule.courses[0].meeting_count == 1
    assert schedule.courses[0].meetings[0].day == "Monday"


def test_complete_class_is_not_duplicated_as_calendar_event():
    events = [
        {
            "title": "Biology",
            "day": "Tuesday",
            "start_time": "9:00am",
            "end_time": "10:20am",
            "event_type": "class",
        }
    ]

    grouped_courses = [
        {
            "course_name": "Biology",
            "meetings": [
                {
                    "day": "Tuesday",
                    "start_time": "9:00am",
                    "end_time": "10:20am",
                }
            ],
        }
    ]

    schedule = build_schedule(events, grouped_courses)

    assert len(schedule.courses) == 1
    assert len(schedule.events) == 0


def test_travel_event_remains_calendar_event():
    events = [
        {
            "title": "Bus",
            "day": "Monday",
            "start_time": "9:40am",
            "end_time": None,
            "event_type": "travel",
        }
    ]

    schedule = build_schedule(events, [])

    assert len(schedule.events) == 1
    assert schedule.events[0].title == "Bus"
    assert schedule.events[0].event_type == "travel"
    assert schedule.events[0].end_time is None


def test_incomplete_class_is_preserved_for_review():
    events = [
        {
            "title": "Computer Algorithms Recitation",
            "day": "Wednesday",
            "start_time": "7:45pm",
            "end_time": None,
            "event_type": "class",
        }
    ]

    schedule = build_schedule(events, [])

    assert len(schedule.events) == 1
    assert schedule.events[0].needs_review is True
    assert schedule.events[0].end_time is None


def test_incomplete_class_is_not_added_to_course():
    events = [
        {
            "title": "Computer Algorithms Recitation",
            "day": "Wednesday",
            "start_time": "7:45pm",
            "end_time": None,
            "event_type": "class",
        }
    ]

    grouped_courses = [
        {
            "course_name": "Computer Algorithms Recitation",
            "meetings": [
                {
                    "day": "Wednesday",
                    "start_time": "7:45pm",
                    "end_time": None,
                }
            ],
        }
    ]

    schedule = build_schedule(events, grouped_courses)

    assert len(schedule.courses) == 0
    assert len(schedule.events) == 1
    assert schedule.events[0].needs_review is True


def test_recurrence_information_is_preserved():
    events = [
        {
            "title": "Crochet Club",
            "day": "Tuesday",
            "start_time": "6:00pm",
            "end_time": "8:00pm",
            "event_type": "extracurricular",
            "is_recurring": True,
            "recurrence_days": ["Tuesday", "Thursday"],
        }
    ]

    schedule = build_schedule(events, [])

    assert schedule.events[0].is_recurring is True
    assert schedule.events[0].recurrence_days == [
        "Tuesday",
        "Thursday",
    ]


def test_metadata_is_preserved():
    metadata = {
        "institution": "Rutgers University",
        "semester": "Fall",
        "academic_year": "2026-2027",
    }

    schedule = build_schedule([], [], metadata=metadata)

    assert schedule.institution == "Rutgers University"
    assert schedule.semester == "Fall"
    assert schedule.academic_year == "2026-2027"


def test_multiple_meetings_have_correct_count():
    grouped_courses = [
        {
            "course_name": "Global Sci-Fi",
            "location": "Murray Hall",
            "meetings": [
                {
                    "day": "Tuesday",
                    "start_time": "2:00pm",
                    "end_time": "3:20pm",
                },
                {
                    "day": "Thursday",
                    "start_time": "2:00pm",
                    "end_time": "3:20pm",
                },
            ],
        }
    ]

    schedule = build_schedule([], grouped_courses)

    assert schedule.courses[0].meeting_count == 2
    assert len(schedule.courses[0].meetings) == 2