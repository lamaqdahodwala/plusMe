
from app.interpretation.candidate_parser import (
    parse_event_candidates,
)


SAMPLE_CANDIDATES = [
    {
        "day": "Monday",
        "raw_text": (
            "Minds, Machines &People\n"
            "10:20-11:40am\n"
            "Scott Hall"
        ),
        "bounding_box": {
            "x": 16,
            "y": 229,
            "width": 203,
            "height": 62,
        },
    },
    {
        "day": "Tuesday",
        "raw_text": (
            "Intro to Finance\n"
            "10:20am - 1:20pm\n"
            "Rutgers Business School - New\n"
            "Brunswick"
        ),
        "bounding_box": {
            "x": 232,
            "y": 229,
            "width": 203,
            "height": 142,
        },
    },
    {
        "day": "Monday",
        "raw_text": "Bus, 9:40am",
        "bounding_box": {
            "x": 16,
            "y": 197,
            "width": 203,
            "height": 30,
        },
    },
    {
        "day": "Wednesday",
        "raw_text": (
            "Comp Alg Recitation\n"
            "7:45pm, Beck Hall"
        ),
        "bounding_box": {
            "x": 448,
            "y": 681,
            "width": 204,
            "height": 42,
        },
    },
]


def main():

    events = parse_event_candidates(
        SAMPLE_CANDIDATES
    )

    for index, event in enumerate(events, start=1):

        print(f"\nEVENT {index}")

        for key, value in event.items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()
