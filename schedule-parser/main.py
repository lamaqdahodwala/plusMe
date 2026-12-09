from app.detection.event_regions import (
    detect_event_regions,
    assign_text_to_regions,
    build_event_candidates,
)

from app.interpretation.event_pipeline import (
    process_event_candidates,
)

from app.preprocessing.images import preprocess_image
from app.ocr.engine import OCREngine
from app.ingestion.loaders import load_document

from app.detection.calendar_columns import detect_weekday_columns

from app.interpretation.course_grouper import group_courses

def main():

    pages, metadata = load_document("dataset/raw/images/528560125_777765724756524_866849540196552192_n.png")


    image = pages[0]
    
    # 2. Preprocess
    processed = preprocess_image(image)
    enhanced_image = processed["enhanced"]

    # 3. OCR
    ocr_engine = OCREngine()
    ocr_result = ocr_engine.extract_text(enhanced_image)
    text_blocks = ocr_result["text_blocks"]

    # 4. Detect weekday columns
    weekday_columns = detect_weekday_columns(text_blocks)

    print("\nDETECTED WEEKDAY COLUMNS")
    for column in weekday_columns:
        print(column)
        
    # 5. Detect visual event regions
    regions, mask = detect_event_regions(
        processed["enlarged_bgr"]
    )
    print("\nDETECTED EVENT REGIONS")
    print(f"Found {len(regions)} regions")
        
    # 6. Assign OCR text to detected regions
    assigned_regions = assign_text_to_regions(
        regions,
        text_blocks,
    )

    # 7. Build event candidates
    candidates = build_event_candidates(
        assigned_regions,
        weekday_columns,
    )

    # 8. Parse candidates
    parsed_events = process_event_candidates(candidates)

    for event in parsed_events:
        print("\nEXTRACTED EVENT")
        print(event)
        
    courses = group_courses(parsed_events)

    print("\nGROUPED COURSES")

    for course in courses:
        print(course)


if __name__ == "__main__":
    main()