
import re
from typing import Optional


TRAVEL_KEYWORDS = {
    "bus", "shuttle", "walk", "walking", "drive",
    "driving", "train", "transit", "travel", "commute"
}

TRAVEL_ROUTE_NAMES = {"lx", "rexl", "rexb"}

PERSONAL_KEYWORDS = {
    "study", "studying", "appointment", "meeting",
    "gym", "work", "personal", "dinner", "lunch",
    "doctor", "dentist", "shopping"
}

CLASS_KEYWORDS = {
    "lecture", "recitation", "lab", "laboratory",
    "seminar", "discussion", "class", "course"
}

EXTRACURRICULAR_KEYWORDS = {
    "club", "society", "organization", "association",
    "volunteer", "workshop"
}

COURSE_CODE_PATTERN = re.compile(
    r"\b(?:\d{2,3}:\d{3}:\d{3}|[A-Z]{2,5}\s?\d{2,4})\b",
    re.IGNORECASE
)

ACADEMIC_TITLE_INDICATORS = {
    "introduction", "intro", "finance",
    "analytics", "mathematics", "biology",
    "chemistry", "physics", "computer",
    "science", "history", "economics",
    "psychology", "literature",
    "data", "structures", "programming",
    "engineering", "statistics", "accounting",
    "sociology", "philosophy", "geography",
    "algorithm", "algorithms"
}


def normalize_text(value: Optional[str]) -> str:
    if not value:
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(value)
    ).strip().lower()


def classify_event(
    title: Optional[str] = None,
    location: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    is_recurring: bool = False,
):
    title = normalize_text(title)
    location = normalize_text(location)

    words = set(re.findall(r"[a-z0-9]+", title))

    scores = {
        "class": 0.0,
        "travel": 0.0,
        "personal": 0.0,
        "extracurricular": 0.0,
    }

    reasons = {
        category: []
        for category in scores
    }

    # Specific extracurricular context takes priority
    # over generic words such as "meeting".
    is_extracurricular = bool(
        words.intersection(EXTRACURRICULAR_KEYWORDS)
    )

    # Travel evidence
    if title in TRAVEL_ROUTE_NAMES:
        scores["travel"] += 5
        reasons["travel"].append("Recognized transit route")

    if words.intersection(TRAVEL_KEYWORDS):
        scores["travel"] += 5
        reasons["travel"].append("Travel-related title")

    # Personal-event evidence
    if words.intersection(PERSONAL_KEYWORDS):
        if not (
            is_extracurricular
            and "meeting" in words
        ):
            scores["personal"] += 5
            reasons["personal"].append(
                "Personal-event keyword"
            )

    # Extracurricular evidence
    if is_extracurricular:
        scores["extracurricular"] += 5
        reasons["extracurricular"].append(
            "Extracurricular-event keyword"
        )

    # Strong academic evidence
    if words.intersection(CLASS_KEYWORDS):
        scores["class"] += 5
        reasons["class"].append("Class-related keyword")

    if COURSE_CODE_PATTERN.search(title):
        scores["class"] += 6
        reasons["class"].append("Course code detected")

    # Scheduled-event context
    if start_time and end_time and location:
        scores["class"] += 2
        reasons["class"].append(
            "Scheduled event with a physical location"
        )

    if is_recurring and start_time and end_time and location:
        scores["class"] += 1
        reasons["class"].append(
            "Recurring scheduled event"
        )

    # Academic subject/title indicators
    if words.intersection(ACADEMIC_TITLE_INDICATORS):
        scores["class"] += 2
        reasons["class"].append(
            "Academic subject/title indicator"
        )

    ranked = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    best_category, best_score = ranked[0]
    second_score = ranked[1][1]

    if best_score == 0:
        return {
            "classification": "unknown",
            "confidence": 0.0,
            "reason": "Insufficient evidence."
        }

    if best_score == second_score:
        return {
            "classification": "unknown",
            "confidence": 0.0,
            "reason": "Conflicting classification evidence."
        }

    if best_category == "class" and best_score < 3:
        return {
            "classification": "unknown",
            "confidence": 0.0,
            "reason": "Insufficient academic evidence."
        }

    confidence = min(best_score / 6, 0.95)

    return {
        "classification": best_category,
        "confidence": round(confidence, 2),
        "reason": "; ".join(reasons[best_category]),
    }
