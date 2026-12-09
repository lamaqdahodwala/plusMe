
import re


WEEKDAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

DAY_ALIASES = {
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


def get_box_coordinates(box):
    """
    Convert OCR polygon coordinates into a standard rectangle.
    """
    xs = [point[0] for point in box]
    ys = [point[1] for point in box]

    return {
        "x": min(xs),
        "y": min(ys),
        "width": max(xs) - min(xs),
        "height": max(ys) - min(ys),
        "center_x": sum(xs) / len(xs),
        "center_y": sum(ys) / len(ys),
    }


def normalize_header(text):
    """
    Normalize weekday header text.
    """
    return re.sub(r"[^A-Z]", "", text.upper())


def detect_weekday_columns(text_blocks):
    """
    Detect weekday headers and their horizontal positions.

    Missing weekday headers can be inferred when they fall
    between two recognized weekdays in the visual sequence.
    """

    detected = []

    for block in text_blocks:
        text = normalize_header(block["text"])
        coordinates = get_box_coordinates(
            block["bounding_box"]
        )

        day = DAY_ALIASES.get(text)

        if day and coordinates["center_y"] < 100:
            detected.append({
                "day": day,
                "center_x": coordinates["center_x"],
            })

    detected.sort(key=lambda item: item["center_x"])

    # Infer missing weekday headers between recognized days.
    completed = list(detected)

    for left, right in zip(detected, detected[1:]):
        left_index = WEEKDAYS.index(left["day"])
        right_index = WEEKDAYS.index(right["day"])

        missing_count = right_index - left_index - 1

        if missing_count <= 0:
            continue

        spacing = (
            right["center_x"] - left["center_x"]
        ) / (missing_count + 1)

        for offset in range(1, missing_count + 1):
            completed.append({
                "day": WEEKDAYS[left_index + offset],
                "center_x": (
                    left["center_x"] + spacing * offset
                ),
            })

    completed.sort(key=lambda item: item["center_x"])

    return completed


def assign_day_to_block(block, weekday_columns):
    """
    Assign an OCR block to its nearest weekday column.

    Returns None if no reliable column assignment is possible.
    """

    if not weekday_columns:
        return None

    coordinates = get_box_coordinates(
        block["bounding_box"]
    )

    center_x = coordinates["center_x"]

    nearest = min(
        weekday_columns,
        key=lambda column: abs(
            column["center_x"] - center_x
        ),
    )

    distances = [
        abs(
            weekday_columns[index + 1]["center_x"]
            - weekday_columns[index]["center_x"]
        )
        for index in range(len(weekday_columns) - 1)
    ]

    if distances:
        max_distance = min(distances) / 2
    else:
        max_distance = 100

    if abs(nearest["center_x"] - center_x) > max_distance:
        return None

    return nearest["day"]