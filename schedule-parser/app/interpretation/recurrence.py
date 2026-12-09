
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

def normalize_title(title):
    if not title:
        return ""

    return " ".join(str(title).lower().split())


def get_recurrence_key(event):
    """
    Events are considered matching when they share:
    - normalized title
    - start time
    - end time
    - location
    """

    return (
        normalize_title(event.get("title")),
        event.get("start_time"),
        event.get("end_time"),
        normalize_title(event.get("location")),
    )


def detect_recurrence(events):
    groups = defaultdict(list)

    # Group matching events.
    for index, event in enumerate(events):
        key = get_recurrence_key(event)

        if key[0]:
            groups[key].append(index)

    # Enrich each event.
    enriched_events = [dict(event) for event in events]

    for indices in groups.values():
        days = sorted(
            {
                enriched_events[index].get("day")
                for index in indices
                if enriched_events[index].get("day")
            },
            key=lambda day: DAY_ORDER.get(day, 99),
        )

        is_recurring = len(days) >= 2

        for index in indices:
            enriched_events[index]["is_recurring"] = is_recurring
            enriched_events[index]["recurrence_days"] = sorted(days)

    # Events without a usable title.
    for event in enriched_events:
        event.setdefault("is_recurring", False)
        event.setdefault("recurrence_days", [])

    return enriched_events
