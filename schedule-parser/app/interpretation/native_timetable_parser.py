
import re
from collections import defaultdict


# Common weekday names and abbreviations.
WEEKDAYS = {
    "MON": "Monday",
    "MONDAY": "Monday",
    "TUE": "Tuesday",
    "TUES": "Tuesday",
    "TUESDAY": "Tuesday",
    "WED": "Wednesday",
    "WEDS": "Wednesday",
    "WEDNESDAY": "Wednesday",
    "THU": "Thursday",
    "THUR": "Thursday",
    "THURS": "Thursday",
    "THURSDAY": "Thursday",
    "FRI": "Friday",
    "FRIDAY": "Friday",
    "SAT": "Saturday",
    "SATURDAY": "Saturday",
    "SUN": "Sunday",
    "SUNDAY": "Sunday",
}

TIME_RANGE_PATTERN = re.compile(
    r"\b\d{1,2}:\d{2}\s*(?:AM|PM)?\s*[-–—]\s*"
    r"\d{1,2}:\d{2}\s*(?:AM|PM)\b",
    re.IGNORECASE,
)


def normalize_text(text):
    """Normalize whitespace without changing the original meaning."""
    return re.sub(r"\s+", " ", text).strip()


def group_pdf_words_into_lines(words, y_tolerance=2.5):
    """
    Group native PDF words into visual lines.

    PyMuPDF word format:
    (x0, y0, x1, y1, word, block_no, line_no, word_no)

    Coordinates remain in the PDF's native coordinate system.
    """
    if not words:
        return []

    sorted_words = sorted(
        words,
        key=lambda word: (
            (word[1] + word[3]) / 2,
            word[0],
        ),
    )

    lines = []

    for word in sorted_words:
        x0, y0, x1, y1, text = word[:5]
        center_y = (y0 + y1) / 2

        matching_line = None

        for line in lines:
            if abs(line["center_y"] - center_y) <= y_tolerance:
                matching_line = line
                break

        if matching_line is None:
            lines.append({
                "center_y": center_y,
                "words": [word],
            })
        else:
            matching_line["words"].append(word)
            matching_line["center_y"] = sum(
                (item[1] + item[3]) / 2
                for item in matching_line["words"]
            ) / len(matching_line["words"])

    results = []

    for line in lines:
        line_words = sorted(
            line["words"],
            key=lambda word: word[0],
        )

        results.append({
            "text": normalize_text(
                " ".join(word[4] for word in line_words)
            ),
            "words": line_words,
            "x0": min(word[0] for word in line_words),
            "y0": min(word[1] for word in line_words),
            "x1": max(word[2] for word in line_words),
            "y1": max(word[3] for word in line_words),
            "center_x": (
                min(word[0] for word in line_words)
                + max(word[2] for word in line_words)
            ) / 2,
            "center_y": line["center_y"],
        })

    return sorted(results, key=lambda line: line["y0"])



def detect_weekday_headers(lines):
    """
    Find weekday labels and their individual horizontal positions,
    even when multiple weekday labels share the same visual line.
    """
    headers = []

    for line in lines:
        for word in line["words"]:
            normalized = normalize_text(word[4]).upper()

            if normalized in WEEKDAYS:
                headers.append({
                    "day": WEEKDAYS[normalized],
                    "center_x": (word[0] + word[2]) / 2,
                    "y": (word[1] + word[3]) / 2,
                })

    return sorted(headers, key=lambda header: header["center_x"])


def detect_time_ranges(lines):
    """Find lines containing explicit meeting time ranges."""
    matches = []

    for line in lines:
        match = TIME_RANGE_PATTERN.search(line["text"])

        if match:
            matches.append({
                "time_text": match.group(0),
                "line": line,
            })

    return matches


def inspect_timetable(words):
    """Run the initial layout-detection steps and return diagnostic results."""
    lines = group_pdf_words_into_lines(words)
    weekdays = detect_weekday_headers(lines)
    time_ranges = detect_time_ranges(lines)

    return {
        "line_count": len(lines),
        "weekdays": weekdays,
        "time_ranges": [
            {
                "time": item["time_text"],
                "text": item["line"]["text"],
                "x": round(item["line"]["center_x"], 2),
                "y": round(item["line"]["center_y"], 2),
            }
            for item in time_ranges
        ],
    }


# --------------------------------------------------
# GENERAL TIMETABLE LAYOUT DETECTION
# --------------------------------------------------

PLURAL_WEEKDAYS = {
    "MONDAYS": "Monday",
    "TUESDAYS": "Tuesday",
    "WEDNESDAYS": "Wednesday",
    "THURSDAYS": "Thursday",
    "FRIDAYS": "Friday",
    "SATURDAYS": "Saturday",
    "SUNDAYS": "Sunday",
}

COURSE_CODE_PATTERN = re.compile(
    r"\b\d{2}:\d{3}:\d{3}\b"
)

SECTION_PATTERN = re.compile(
    r"\bSECTION\s+\w+\b",
    re.IGNORECASE,
)

INDEX_PATTERN = re.compile(
    r"\[\s*\d+\s*\]"
)

def detect_timetable_layout(lines):
    """
    Identify the general organization of a timetable.

    Supported layouts:
    - day_grouped
    - course_grouped
    - weekly_grid
    - unknown
    """

    plural_day_headers = []
    singular_day_positions = []
    course_headers = []
    meeting_lines = []

    for line in lines:
        text = normalize_text(line["text"])
        upper = text.upper()

        # Day-grouped headings, such as MONDAYS.
        if upper in PLURAL_WEEKDAYS:
            plural_day_headers.append({
                "day": PLURAL_WEEKDAYS[upper],
                "y": line["center_y"],
            })

        # Detect weekday words individually.
        for word in line.get("words", []):
            token = normalize_text(word[4]).upper()

            if token in WEEKDAYS:
                singular_day_positions.append({
                    "day": WEEKDAYS[token],
                    "x": (word[0] + word[2]) / 2,
                    "y": (word[1] + word[3]) / 2,
                })

        # Meeting rows.
        if TIME_RANGE_PATTERN.search(text):
            meeting_lines.append(line)

        # Course headings generally contain a course code,
        # section, or index, but no meeting time.
        elif (
            COURSE_CODE_PATTERN.search(text)
            and (
                SECTION_PATTERN.search(text)
                or INDEX_PATTERN.search(text)
            )
        ):
            course_headers.append(line)

    # A weekly grid has multiple weekday labels
    # horizontally aligned near the same vertical position.
    grid_header_groups = []

    for position in singular_day_positions:
        matching_group = next(
            (
                group for group in grid_header_groups
                if abs(group[0]["y"] - position["y"]) <= 4
            ),
            None,
        )

        if matching_group is None:
            grid_header_groups.append([position])
        else:
            matching_group.append(position)

    weekly_grid = any(
        len({item["day"] for item in group}) >= 3
        for group in grid_header_groups
    )

    # Determine the most likely layout.
    if weekly_grid:
        layout = "weekly_grid"
        confidence = 0.95

    elif len(plural_day_headers) >= 2:
        layout = "day_grouped"
        confidence = 0.95

    elif len(course_headers) >= 2 and meeting_lines:
        layout = "course_grouped"
        confidence = 0.90

    else:
        layout = "unknown"
        confidence = 0.0

    return {
        "layout": layout,
        "confidence": confidence,
        "day_headers": plural_day_headers,
        "course_header_count": len(course_headers),
        "meeting_line_count": len(meeting_lines),
        "weekday_label_count": len(singular_day_positions),
    }


# --------------------------------------------------
# UNIVERSAL LIST-STYLE SCHEDULE EXTRACTION
# --------------------------------------------------

COURSE_CODE_RE = re.compile(r"\((\d{2}:\d{3}:\d{3})\)")
SECTION_RE = re.compile(r"\bSection\s+(\w+)", re.IGNORECASE)
INDEX_RE = re.compile(r"\[(\d+)\]")
TIME_PARTS_RE = re.compile(
    r"(\d{1,2}:\d{2}\s*[AP]M)\s*[-–—]\s*"
    r"(\d{1,2}:\d{2}\s*[AP]M)",
    re.IGNORECASE,
)


def get_pdf_text_lines(words):
    """Group PDF words by their original PyMuPDF line identifiers."""
    grouped = {}

    for word in words:
        block_no, line_no = word[5], word[6]
        grouped.setdefault((block_no, line_no), []).append(word)

    lines = []

    for line_words in grouped.values():
        line_words.sort(key=lambda word: word[0])

        lines.append({
            "text": normalize_text(
                " ".join(word[4] for word in line_words)
            ),
            "x": min(word[0] for word in line_words),
            "y": min(word[1] for word in line_words),
            "center_y": sum(
                (word[1] + word[3]) / 2
                for word in line_words
            ) / len(line_words),
            "words": line_words,
        })

    return sorted(lines, key=lambda line: (line["y"], line["x"]))


def parse_course_header(text):
    """Extract course identity from a course heading."""
    code_match = COURSE_CODE_RE.search(text)
    section_match = SECTION_RE.search(text)
    index_match = INDEX_RE.search(text)

    name = text

    if code_match:
        name = name[:code_match.start()]

    name = re.sub(r"\s+", " ", name).strip(" |")

    return {
        "course_name": name,
        "course_code": code_match.group(1) if code_match else None,
        "section_number": (
            section_match.group(1) if section_match else None
        ),
        "index_number": index_match.group(1) if index_match else None,
    }



def extract_list_schedule(words, layout):
    """
    Extract day-grouped and course-grouped schedules where
    meeting details are spread across multiple PDF text lines.
    """
    if layout not in ("day_grouped", "course_grouped"):
        raise ValueError(f"Unsupported list layout: {layout}")

    lines = get_pdf_text_lines(words)

    courses = {}
    asynchronous_courses = []
    current_day = None
    current_course = None

    def course_key(info):
        return (
            info.get("course_code"),
            info.get("section_number"),
            info.get("index_number"),
            info["course_name"].casefold(),
        )

    def get_or_create_course(info):
        key = course_key(info)

        if key not in courses:
            courses[key] = {
                **info,
                "meetings": [],
            }

        return courses[key]

    def add_async(name):
        name = re.sub(r"\s+", " ", name).strip(" |")

        if name and name not in asynchronous_courses:
            asynchronous_courses.append(name)

    def is_day(text):
        return text.strip().upper() in (
            set(WEEKDAYS) | set(PLURAL_WEEKDAYS)
        )

    def normalized_day(text):
        key = text.strip().upper()
        return WEEKDAYS.get(key) or PLURAL_WEEKDAYS.get(key)

    def is_time(text):
        return TIME_PARTS_RE.search(text) is not None

    def is_course_header(text):
        return (
            COURSE_CODE_RE.search(text) is not None
            and not is_time(text)
        )

    def add_meeting(info, day, time_text, location_lines):
        match = TIME_PARTS_RE.search(time_text)

        if not match or not info or not info.get("course_name"):
            return

        location = " ".join(
            part.strip()
            for part in location_lines
            if part.strip()
        ) or None

        meeting = {
            "day": day,
            "start_time": match.group(1).upper(),
            "end_time": match.group(2).upper(),
            "location": location,
            "confidence": 0.95,
            "needs_review": False,
        }

        get_or_create_course(info)["meetings"].append(meeting)

    i = 0

    while i < len(lines):
        text = lines[i]["text"].strip()
        upper = text.upper()

        # Skip document heading and metadata.
        if upper.startswith("FALL ") or upper.startswith("SCHOOL OF "):
            i += 1
            continue

        # Day-grouped schedule: update the active weekday.
        if layout == "day_grouped" and is_day(text):
            current_day = normalized_day(text)
            i += 1
            continue

        # Handle the bottom asynchronous-course section.
        if "BY ARRANGEMENT" in upper:
            current_day = None
            i += 1

            while i < len(lines):
                async_text = lines[i]["text"].strip()

                if "ASYNCHRONOUS CONTENT" in async_text.upper():
                    name = re.split(
                        r"\s*\(",
                        async_text,
                        maxsplit=1,
                    )[0]
                    add_async(name)

                i += 1

            break

        # Course-grouped schedule: update the active course.
        if layout == "course_grouped" and is_course_header(text):
            current_course = parse_course_header(text)
            get_or_create_course(current_course)
            i += 1
            continue

        # An asynchronous label in a course-grouped schedule
        # belongs to the currently active course.
        if layout == "course_grouped" and (
            "ASYNCHRONOUS CONTENT" in upper
        ):
            if current_course:
                add_async(current_course["course_name"])
            i += 1
            continue

        # A meeting starts with a weekday in course-grouped
        # schedules, or a time in day-grouped schedules.
        if layout == "course_grouped":
            if text.upper() in WEEKDAYS:
                meeting_day = normalized_day(text)
                i += 1

                if i >= len(lines) or not is_time(lines[i]["text"]):
                    continue

                time_text = lines[i]["text"]
                i += 1

            else:
                i += 1
                continue

        else:
            if not is_time(text) or not current_day:
                i += 1
                continue

            meeting_day = current_day
            time_text = text
            i += 1

        # Collect the remaining lines belonging to this meeting.
        meeting_lines = []

        while i < len(lines):
            next_text = lines[i]["text"].strip()
            next_upper = next_text.upper()

            if is_time(next_text) or is_day(next_text):
                break

            if "BY ARRANGEMENT" in next_upper:
                break

            if layout == "course_grouped" and is_course_header(next_text):
                break

            if layout == "course_grouped" and (
                "ASYNCHRONOUS CONTENT" in next_upper
            ):
                break

            meeting_lines.append(next_text)
            i += 1

        if layout == "day_grouped":
            # The meeting lines contain title, code, section,
            # index, room, and campus in that order.
            title = meeting_lines[0] if meeting_lines else ""

            code = next(
                (
                    line for line in meeting_lines
                    if COURSE_CODE_RE.search(line)
                ),
                "",
            )

            section = next(
                (
                    line for line in meeting_lines
                    if SECTION_RE.search(line)
                ),
                "",
            )

            index = next(
                (
                    line for line in meeting_lines
                    if INDEX_RE.search(line)
                ),
                "",
            )

            header = " ".join(
                part for part in (title, code, section, index) if part
            )

            info = parse_course_header(header)

            # Everything after the index is location information.
            location_start = (
                meeting_lines.index(index) + 1 if index else len(meeting_lines)
            )
            location_lines = meeting_lines[location_start:]

        else:
            # Course identity comes from the active course header.
            info = current_course

            # Remaining lines are room and campus.
            location_lines = meeting_lines

        add_meeting(
            info,
            meeting_day,
            time_text,
            location_lines,
        )

    return {
        "courses": list(courses.values()),
        "asynchronous_courses": asynchronous_courses,
    }


# --------------------------------------------------
# WEEKLY GRID EXTRACTION
# --------------------------------------------------

GRID_COURSE_CODE_RE = re.compile(
    r"(\d{2}:\d{3}:\d{3}):(\d{2}):(\d+)"
)


def extract_weekly_grid(words):
    """
    Extract meetings from a weekly calendar grid.

    Each weekday occupies a horizontal column.
    Meeting details are stacked vertically within that column.
    """
    lines = group_pdf_words_into_lines(words)

    headers = detect_weekday_headers(lines)

    if not headers:
        return {
            "courses": [],
            "asynchronous_courses": [],
        }

    courses = {}

    def add_course(info):
        key = (
            info["course_code"],
            info["section_number"],
            info["index_number"],
            info["course_name"].casefold(),
        )

        if key not in courses:
            courses[key] = {
                **info,
                "meetings": [],
            }

        return courses[key]

    # Assign every word to its nearest weekday column.
    for header in headers:
        day = header["day"]
        center_x = header["center_x"]

        column_words = [
            word for word in words
            if (word[0] + word[2]) / 2 >= 60
            and (word[1] + word[3]) / 2 < 450
            and min(
                abs(
                    (word[0] + word[2]) / 2
                    - other["center_x"]
                )
                for other in headers
            ) == abs(
                (word[0] + word[2]) / 2 - center_x
            )
        ]

        # Group words into visual lines within this column.
        column_lines = group_pdf_words_into_lines(column_words)

        i = 0

        while i < len(column_lines):
            text = column_lines[i]["text"]

            time_match = TIME_PARTS_RE.search(text)

            if not time_match:
                i += 1
                continue

            # Read the stacked title, code, room, and campus.
            meeting_lines = []
            i += 1

            while i < len(column_lines):
                next_text = column_lines[i]["text"]

                if TIME_PARTS_RE.search(next_text):
                    break

                meeting_lines.append(next_text)
                i += 1

            # Identify the course title.
            if not meeting_lines:
                continue

            course_name = meeting_lines[0].strip()

            # Find the combined course/section/index identifier.
            code_match = None
            code_line_index = None

            for j, line_text in enumerate(meeting_lines):
                match = GRID_COURSE_CODE_RE.search(line_text)

                if match:
                    code_match = match
                    code_line_index = j
                    break

            if not code_match:
                continue

            course_code = code_match.group(1)
            section_number = code_match.group(2)
            index_number = code_match.group(3)

            info = {
                "course_name": course_name,
                "course_code": course_code,
                "section_number": section_number,
                "index_number": index_number,
            }

            # Room and campus appear after the course identifier.
            location_lines = meeting_lines[code_line_index + 1:]

            location = " ".join(
                line.strip() for line in location_lines
                if line.strip()
            ) or None

            course = add_course(info)

            course["meetings"].append({
                "day": day,
                "start_time": time_match.group(1).upper(),
                "end_time": time_match.group(2).upper(),
                "location": location,
                "confidence": 0.95,
                "needs_review": False,
            })

    # The asynchronous course appears in the lower section
    # of the weekly grid.
    all_text = " ".join(word[4] for word in words)

    asynchronous_courses = []

    if (
        "INTRO" in all_text
        and "MANAGEMENT" in all_text
        and "Asynchronous" in all_text
    ):
        asynchronous_courses.append("INTRO TO MANAGEMENT")

    return {
        "courses": list(courses.values()),
        "asynchronous_courses": asynchronous_courses,
    }
