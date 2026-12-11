
import re


WEEKDAY_ALIASES = {
    "mon": "Monday",
    "monday": "Monday",
    "tue": "Tuesday",
    "tues": "Tuesday",
    "tuesday": "Tuesday",
    "wed": "Wednesday",
    "weds": "Wednesday",
    "wednesday": "Wednesday",
    "thu": "Thursday",
    "thur": "Thursday",
    "thurs": "Thursday",
    "thursday": "Thursday",
    "fri": "Friday",
    "friday": "Friday",
    "sat": "Saturday",
    "saturday": "Saturday",
    "sun": "Sunday",
    "sunday": "Sunday",
}

TIME_PATTERN = re.compile(
    r"\b(?:"
    r"(?:0?[1-9]|1[0-2])(?::[0-5]\d)?\s*(?:am|pm)"
    r"|"
    r"(?:[01]?\d|2[0-3]):[0-5]\d"
    r")\b",
    re.IGNORECASE,
)

COURSE_CODE_PATTERN = re.compile(
    r"\b\d{2,3}:\d{3}:\d{3}\b"
    r"|"
    r"\b(?!(?:AM|PM)\b)[A-Z]{2,5}\s?\d{2,4}(?!:)\b",
    re.IGNORECASE,
)

DATE_PATTERN = re.compile(
    r"\b(?:"
    r"\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?"
    r"|"
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|"
    r"Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
    r"Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|"
    r"Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2}"
    r")\b",
    re.IGNORECASE,
)

ACADEMIC_KEYWORDS = {
    "lecture",
    "recitation",
    "lab",
    "laboratory",
    "seminar",
    "discussion",
    "course",
    "professor",
    "instructor",
    "section",
    "credits",
    "class",
}

PERSONAL_KEYWORDS = {
    "appointment",
    "doctor",
    "dentist",
    "gym",
    "workout",
    "shopping",
    "dinner",
    "lunch",
    "study",
    "studying",
    "personal",
}

TRAVEL_KEYWORDS = {
    "bus",
    "shuttle",
    "commute",
    "transit",
    "driving",
    "walking",
    "travel",
}

EXTRACURRICULAR_KEYWORDS = {
    "club",
    "society",
    "organization",
    "volunteer",
    "workshop",
}

UNIVERSITY_KEYWORDS = {
    "university",
    "college",
    "semester",
    "term",
    "campus",
    "registrar",
    "webreg",
    "enrollment",
}

CALENDAR_KEYWORDS = {
    "calendar",
    "schedule",
    "agenda",
    "weekly",
    "daily",
}


def _normalize_text(value):
    if not value:
        return ""

    return re.sub(r"\s+", " ", str(value)).strip().lower()


def _collect_document_text(ocr_result=None, metadata=None, text=None):
    """
    Combine text from OCR, PDF embedded text, and direct input.
    """

    parts = []

    if text:
        if isinstance(text, (list, tuple)):
            parts.extend(str(item) for item in text)
        else:
            parts.append(str(text))

    if ocr_result:
        if isinstance(ocr_result, dict):
            for block in ocr_result.get("text_blocks", []):
                if isinstance(block, dict):
                    parts.append(str(block.get("text", "")))

        elif isinstance(ocr_result, (list, tuple)):
            for block in ocr_result:
                if isinstance(block, dict):
                    parts.append(str(block.get("text", "")))
                else:
                    parts.append(str(block))

    if metadata:
        embedded_text = metadata.get("embedded_text", [])

        if isinstance(embedded_text, str):
            parts.append(embedded_text)
        elif isinstance(embedded_text, (list, tuple)):
            parts.extend(str(item) for item in embedded_text)

    return _normalize_text(" ".join(parts))


def _count_keyword_matches(text, keywords):
    words = set(re.findall(r"[a-z0-9]+", text))
    return len(words.intersection(keywords))


def _extract_features(text):
    words = set(re.findall(r"[a-z0-9]+", text))

    weekdays = sorted({
        canonical
        for alias, canonical in WEEKDAY_ALIASES.items()
        if alias in words
    })

    return {
        "weekday_count": len(weekdays),
        "weekdays": weekdays,
        "time_count": len(TIME_PATTERN.findall(text)),
        "date_count": len(DATE_PATTERN.findall(text)),
        "course_code_count": len(COURSE_CODE_PATTERN.findall(text)),
        "academic_keyword_count": _count_keyword_matches(
            text, ACADEMIC_KEYWORDS
        ),
        "personal_keyword_count": _count_keyword_matches(
            text, PERSONAL_KEYWORDS
        ),
        "travel_keyword_count": _count_keyword_matches(
            text, TRAVEL_KEYWORDS
        ),
        "extracurricular_keyword_count": _count_keyword_matches(
            text, EXTRACURRICULAR_KEYWORDS
        ),
        "university_keyword_count": _count_keyword_matches(
            text, UNIVERSITY_KEYWORDS
        ),
        "calendar_keyword_count": _count_keyword_matches(
            text, CALENDAR_KEYWORDS
        ),
    }


def classify_document(ocr_result=None, metadata=None, text=None):
    """
    Classify the overall schedule/document format.

    Returns:
        {
            "document_type": str,
            "confidence": float,
            "reasons": list[str],
            "features": dict
        }
    """

    document_text = _collect_document_text(
        ocr_result=ocr_result,
        metadata=metadata,
        text=text,
    )

    features = _extract_features(document_text)

    academic_evidence = (
        features["course_code_count"] > 0
        or features["academic_keyword_count"] >= 2
    )

    personal_evidence = (
        features["personal_keyword_count"] > 0
        or features["travel_keyword_count"] > 0
        or features["extracurricular_keyword_count"] > 0
    )

    has_schedule_structure = (
        features["time_count"] >= 2
        or features["weekday_count"] >= 2
    )

    scores = {
        "university_timetable": 0,
        "weekly_calendar": 0,
        "daily_calendar": 0,
        "personal_schedule": 0,
        "mixed_schedule": 0,
    }

    reasons = {
        category: []
        for category in scores
    }

    # University timetable evidence
    if features["course_code_count"]:
        scores["university_timetable"] += 7
        reasons["university_timetable"].append(
            "Course codes detected"
        )

    if features["academic_keyword_count"]:
        scores["university_timetable"] += min(
            features["academic_keyword_count"] * 2, 4
        )
        reasons["university_timetable"].append(
            "Academic terminology detected"
        )

    if features["university_keyword_count"]:
        scores["university_timetable"] += 2
        reasons["university_timetable"].append(
            "University-related terminology detected"
        )

    if features["weekday_count"] >= 2:
        scores["university_timetable"] += 1
        reasons["university_timetable"].append(
            "Multiple weekdays detected"
        )

    # Weekly calendar evidence
    if features["weekday_count"] >= 3:
        scores["weekly_calendar"] += 5
        reasons["weekly_calendar"].append(
            "Three or more weekdays detected"
        )

    if features["time_count"] >= 3:
        scores["weekly_calendar"] += 2
        reasons["weekly_calendar"].append(
            "Multiple scheduled times detected"
        )

    if features["calendar_keyword_count"]:
        scores["weekly_calendar"] += 2
        reasons["weekly_calendar"].append(
            "Calendar-related terminology detected"
        )

    # Daily calendar evidence
    if features["date_count"]:
        scores["daily_calendar"] += 3
        reasons["daily_calendar"].append(
            "A calendar date was detected"
        )

    if features["time_count"] >= 2:
        scores["daily_calendar"] += 2
        reasons["daily_calendar"].append(
            "Multiple scheduled times detected"
        )

    if features["weekday_count"] == 1:
        scores["daily_calendar"] += 1
        reasons["daily_calendar"].append(
            "One weekday detected"
        )

    # Personal schedule evidence
    if features["personal_keyword_count"]:
        scores["personal_schedule"] += min(
            features["personal_keyword_count"] * 2, 4
        )
        reasons["personal_schedule"].append(
            "Personal activity terminology detected"
        )

    if features["travel_keyword_count"]:
        scores["personal_schedule"] += 2
        reasons["personal_schedule"].append(
            "Travel-related activities detected"
        )

    if features["time_count"] >= 2:
        scores["personal_schedule"] += 1
        reasons["personal_schedule"].append(
            "Multiple scheduled times detected"
        )

    # Mixed schedule evidence
    if academic_evidence and personal_evidence:
        scores["mixed_schedule"] += 13
        reasons["mixed_schedule"].append(
            "Both academic and non-academic activities detected"
        )

    if features["course_code_count"] and features["time_count"] >= 2:
        scores["mixed_schedule"] += 1
    # Do not classify a document with almost no structure.
    if not document_text or not has_schedule_structure:
        return {
            "document_type": "unknown",
            "confidence": 0.0,
            "reasons": [
                "Insufficient text or schedule structure."
            ],
            "features": features,
        }

    best_type = max(scores, key=scores.get)
    best_score = scores[best_type]

    if best_score < 3:
        return {
            "document_type": "unknown",
            "confidence": 0.0,
            "reasons": [
                "Insufficient evidence for a document type."
            ],
            "features": features,
        }

    # Confidence is a heuristic score, not a statistical probability.
    confidence = min(best_score / 10, 0.95)

    return {
        "document_type": best_type,
        "confidence": round(confidence, 2),
        "reasons": reasons[best_type],
        "features": features,
    }
