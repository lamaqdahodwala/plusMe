
import re


TIME_RANGE_PATTERN = re.compile(
    r"""
    (?P<start_hour>\d{1,2})
    (?::(?P<start_minute>\d{2}))?
    \s*(?P<start_period>am|pm)?
    \s*[-–]\s*
    (?P<end_hour>\d{1,2})
    (?::(?P<end_minute>\d{2}))?
    \s*(?P<end_period>am|pm)
    """,
    re.IGNORECASE | re.VERBOSE,
)

SINGLE_TIME_PATTERN = re.compile(
    r"(?P<hour>\d{1,2})(?::(?P<minute>\d{2}))?\s*(?P<period>am|pm)",
    re.IGNORECASE,
)


def format_time(hour, minute, period):
    """Normalize a time into a consistent format."""

    return (
        f"{int(hour)}:"
        f"{minute or '00'}"
        f"{period.lower()}"
    )


def clean_text(text):
    """Remove leftover separators and whitespace."""

    return re.sub(
        r"^[\s,;:|–-]+|[\s,;:|–-]+$",
        "",
        text,
    ).strip()


def parse_event_candidate(candidate):
    """
    Extract title, times, and location from a visual
    event candidate.

    Does not classify the event.
    Does not invent missing information.
    """

    raw_text = candidate.get("raw_text", "")

    lines = [
        line.strip()
        for line in raw_text.splitlines()
        if line.strip()
    ]

    title = None
    start_time = None
    end_time = None

    # Find a time range first.
    range_match = TIME_RANGE_PATTERN.search(raw_text)

    if range_match:

        start_period = (
            range_match.group("start_period")
            or range_match.group("end_period")
        )

        start_time = format_time(
            range_match.group("start_hour"),
            range_match.group("start_minute"),
            start_period,
        )

        end_time = format_time(
            range_match.group("end_hour"),
            range_match.group("end_minute"),
            range_match.group("end_period"),
        )

        time_match = range_match

    else:

        # Look for a single time.
        single_match = SINGLE_TIME_PATTERN.search(raw_text)

        if single_match:

            start_time = format_time(
                single_match.group("hour"),
                single_match.group("minute"),
                single_match.group("period"),
            )

            time_match = single_match

        else:
            time_match = None

    cleaned_lines = []

    for line in lines:

        if time_match:
            line = time_match.re.sub("", line)

        line = clean_text(line)

        if line:
            cleaned_lines.append(line)

    if cleaned_lines:
        title = cleaned_lines[0]

    location_parts = cleaned_lines[1:]

    location = (
        " ".join(location_parts)
        if location_parts else None
    )

    needs_review = (
        title is None
        or start_time is None
    )

    return {
        "title": title,
        "day": candidate.get("day"),
        "start_time": start_time,
        "end_time": end_time,
        "location": location,
        "raw_text": raw_text,
        "bounding_box": candidate.get("bounding_box"),
        "needs_review": needs_review,
    }


def parse_event_candidates(candidates):
    """Parse a collection of event candidates."""

    return [
        parse_event_candidate(candidate)
        for candidate in candidates
    ]

def extract_events_from_candidates(candidates):
    """
    Convert raw visual candidates into parsed events.
    """

    parsed_events = parse_event_candidates(candidates)

    return parsed_events