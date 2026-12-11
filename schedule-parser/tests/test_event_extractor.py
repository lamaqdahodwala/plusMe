from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.detection.blocks import detect_class_blocks
from app.detection.cropping import crop_event_blocks
from app.ocr.engine import OCREngine
from app.interpretation.event_extractor import extract_event

from schemas import CalendarEvent
import json
from pathlib import Path

from app.detection.calendar_columns import (
    detect_weekday_columns,
    assign_day_to_block,
)

IMAGE_PATH = (
    "dataset/raw/images/"
    "528560125_777765724756524_866849540196552192_n.png"
)


def main():
    ocr = OCREngine()

    pages, metadata = load_document(IMAGE_PATH)

    page = pages[0]
    processed = preprocess_image(page)
    image = processed["original"]
    
    print("\nFULL PAGE OCR")

    page_ocr = ocr.extract_text(image)

    for item in page_ocr["text_blocks"]:
        print(
            item["text"],
            item["bounding_box"]
        )

    blocks, mask = detect_class_blocks(image)
    cropped_events = crop_event_blocks(image, blocks)

    # Test Event 2: Bus, 9:40am
    events = []

    for event_index, event in enumerate(cropped_events):

        ocr_result = ocr.extract_text(event["image"])

        extracted = extract_event(
            event_crop=event["image"],
            ocr_result=ocr_result,
            bounding_box=event["bounding_box"],
        )

        events.append(extracted)

    # Detect weekday columns.
    columns = detect_weekday_columns(page_ocr)

    print("\nDETECTED WEEKDAY COLUMNS")

    for column in columns:
        print(column)

    # Assign weekdays to extracted events.
    events = assign_day_to_block(events, columns)

    output_path = Path("dataset/processed/extracted_events.json")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            [event.model_dump() for event in events],
            file,
            indent=2,
            ensure_ascii=False,
        )

    print(f"\nSaved {len(events)} events to {output_path}")

    print("\nEVENTS WITH ASSIGNED WEEKDAYS")

    for event in events:
        print(
            event.title,
            event.day,
            event.start_time
        )
    
    from app.validation.schedule_builder import build_schedule

    schedule = build_schedule(events)

    print("\nFINAL SCHEDULE")
    print(schedule.model_dump_json(indent=2))

    print("\nCLASS COUNT:", len(schedule.classes))
    print("EVENT COUNT:", len(schedule.events))
    print("REVIEW NOTES:", schedule.notes)

if __name__ == "__main__":
    main()