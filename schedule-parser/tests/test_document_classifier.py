
from app.interpretation.document_classifier import classify_document


def test_university_timetable():
    result = classify_document(
        text="""
        Monday Tuesday Wednesday Thursday Friday
        CS 111 Introduction to Computer Science
        Lecture 10:20am - 11:40am
        MATH 135 Calculus
        Recitation 2:00pm - 3:20pm
        """
    )

    assert result["document_type"] == "university_timetable"
    assert result["confidence"] > 0
    assert result["features"]["course_code_count"] >= 1


def test_weekly_calendar():
    result = classify_document(
        text="""
        Weekly Calendar
        Monday 9:00am Gym
        Tuesday 10:00am Meeting
        Wednesday 11:00am Lunch
        Thursday 1:00pm Study
        Friday 3:00pm Appointment
        """
    )

    assert result["document_type"] == "weekly_calendar"


def test_daily_calendar():
    result = classify_document(
        text="""
        December 9
        9:00am Breakfast
        10:30am Appointment
        1:00pm Meeting
        """
    )

    assert result["document_type"] == "daily_calendar"


def test_personal_schedule():
    result = classify_document(
        text="""
        Personal Schedule
        9:00am Gym
        11:00am Doctor Appointment
        1:00pm Shopping
        """
    )

    assert result["document_type"] == "personal_schedule"


def test_mixed_schedule():
    result = classify_document(
        text="""
        Monday Tuesday Wednesday
        CS 111 Lecture 9:00am
        MATH 135 Class 11:00am
        Bus commute 1:00pm
        Gym 5:00pm
        """
    )

    assert result["document_type"] == "mixed_schedule"


def test_unknown_document():
    result = classify_document(
        text="Welcome to the university. Have a great semester!"
    )

    assert result["document_type"] == "unknown"
    assert result["confidence"] == 0.0


def test_ocr_result_input():
    result = classify_document(
        ocr_result={
            "text_blocks": [
                {"text": "Monday"},
                {"text": "Tuesday"},
                {"text": "Wednesday"},
                {"text": "10:00am"},
                {"text": "11:00am"},
                {"text": "12:00pm"},
            ]
        }
    )

    assert result["document_type"] == "weekly_calendar"


def test_pdf_embedded_text_input():
    result = classify_document(
        metadata={
            "embedded_text": [
                """
                University Semester Schedule
                CS 111 Lecture
                Monday 10:00am
                Tuesday 11:00am
                """
            ]
        }
    )

    assert result["document_type"] == "university_timetable"

def test_time_values_are_not_course_codes():
    result = classify_document(
        text="""
        Personal Schedule
        9:00am Gym
        11:00am Doctor Appointment
        1:00pm Shopping
        """
    )

    assert result["features"]["course_code_count"] == 0
    assert result["document_type"] == "personal_schedule"
