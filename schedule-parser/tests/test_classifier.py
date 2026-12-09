
from app.interpretation.classifier import classify_event


def test_bus_is_travel():
    result = classify_event(
        title="Bus",
        start_time="9:40am",
    )

    assert result["classification"] == "travel"


def test_lx_is_travel():
    result = classify_event(
        title="LX",
        start_time="3:10pm",
    )

    assert result["classification"] == "travel"


def test_recurring_class():
    result = classify_event(
        title="Global Sci-Fi",
        location="Murray Hall",
        start_time="2:00pm",
        end_time="3:20pm",
        is_recurring=True,
    )

    assert result["classification"] == "class"


def test_single_meeting_class():
    result = classify_event(
        title="Intro to Finance",
        location="Rutgers Business School",
        start_time="10:20am",
        end_time="1:20pm",
    )

    assert result["classification"] == "class"


def test_recitation_is_class():
    result = classify_event(
        title="Comp Alg Recitation",
        start_time="7:45pm",
    )

    assert result["classification"] == "class"


def test_crochet_club_is_extracurricular():
    result = classify_event(
        title="Crochet Club",
        location="College Avenue Student Center",
        start_time="6:00pm",
        end_time="8:00pm",
    )

    assert result["classification"] == "extracurricular"


def test_unknown_event():
    result = classify_event(
        title="Claim GooglePlay weekly award",
    )

    assert result["classification"] == "unknown"


def test_psychology_class():
    result = classify_event(
        title="Introduction to Psychology",
        location="Science Building",
        start_time="9:00am",
        end_time="10:20am",
    )
    assert result["classification"] == "class"


def test_data_structures_class():
    result = classify_event(
        title="Data Structures",
        location="Engineering Building",
        start_time="1:00pm",
        end_time="2:20pm",
    )
    assert result["classification"] == "class"


def test_personal_appointment():
    result = classify_event(
        title="Doctor Appointment",
        start_time="11:00am",
        end_time="12:00pm",
    )
    assert result["classification"] == "personal"


def test_study_session():
    result = classify_event(
        title="Study Session",
        location="Library",
        start_time="3:00pm",
        end_time="5:00pm",
    )
    assert result["classification"] == "personal"


def test_club_meeting():
    result = classify_event(
        title="Robotics Club Meeting",
        location="Engineering Building",
        start_time="6:00pm",
        end_time="7:00pm",
    )
    assert result["classification"] == "extracurricular"
