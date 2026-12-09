
from app.interpretation.candidate_parser import (
    extract_events_from_candidates,
)

from app.interpretation.classifier import classify_event
from app.interpretation.recurrence import detect_recurrence


def process_event_candidates(candidates):
    events = extract_events_from_candidates(candidates)

    # Detect repeated events across weekdays.
    events = detect_recurrence(events)

    for event in events:
        result = classify_event(
            title=event.get("title"),
            location=event.get("location"),
            start_time=event.get("start_time"),
            end_time=event.get("end_time"),
            is_recurring=event.get("is_recurring", False),
        )

        event["event_type"] = result["classification"]
        event["classification_confidence"] = result["confidence"]
        event["classification_reason"] = result["reason"]

    return events
