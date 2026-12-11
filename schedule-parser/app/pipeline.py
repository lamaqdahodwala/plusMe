import re
import time
from app.ingestion.loaders import load_document
from app.preprocessing.images import preprocess_image
from app.ocr.engine import OCREngine
from app.interpretation.schedule_builder import build_schedule
from app.detection.calendar_columns import (
    detect_weekday_columns,
)

from app.detection.event_regions import (
    detect_event_regions,
    assign_text_to_regions,
    build_event_candidates,
    get_ocr_box,
)

from app.interpretation.document_classifier import (
    classify_document,
)

from app.interpretation.event_pipeline import (
    process_event_candidates,
)

from app.interpretation.course_grouper import (
    group_courses,
)

from app.interpretation.native_timetable_parser import (
    get_pdf_text_lines,
    detect_timetable_layout,
    extract_list_schedule,
    extract_weekly_grid,
)

WEEKDAY_HEADER_PATTERN = re.compile(
    r"^(MON|TUE|WED|THU|FRI|SAT|SUN|"
    r"MONDAY|TUESDAY|WEDNESDAY|THURSDAY|"
    r"FRIDAY|SATURDAY|SUNDAY)$",
    re.IGNORECASE,
)

DATE_NUMBER_PATTERN = re.compile(
    r"^\d{1,2}$"
)


def assign_day(center_x, weekday_columns):
    """
    Assign an x-coordinate to its nearest weekday column.
    """

    if not weekday_columns:
        return None

    nearest = min(
        weekday_columns,
        key=lambda column: abs(
            column["center_x"] - center_x
        ),
    )

    distances = [
        weekday_columns[index + 1]["center_x"]
        - weekday_columns[index]["center_x"]
        for index in range(len(weekday_columns) - 1)
    ]

    max_distance = min(distances) / 2 if distances else 100

    if abs(nearest["center_x"] - center_x) > max_distance:
        return None

    return nearest["day"]


def is_calendar_decoration(text):
    """
    Identify common calendar headers and date numbers.
    """

    normalized = re.sub(
        r"\s+",
        " ",
        text,
    ).strip()

    if WEEKDAY_HEADER_PATTERN.fullmatch(normalized):
        return True

    if DATE_NUMBER_PATTERN.fullmatch(normalized):
        return True

    return False


def build_unassigned_candidates(
    text_blocks,
    assigned_regions,
    weekday_columns,
):
    """
    Preserve meaningful OCR blocks outside colored regions.

    Excludes obvious calendar decorations.
    """

    assigned_ids = {
        id(block)
        for region in assigned_regions
        for block in region["text_blocks"]
    }

    candidates = []

    for block in text_blocks:

        if id(block) in assigned_ids:
            continue

        text = block.get("text", "").strip()

        if not text:
            continue

        if is_calendar_decoration(text):
            continue

        box = get_ocr_box(block)

        center_x = box["x"] + box["width"] / 2

        candidates.append({
            "title": None,
            "day": assign_day(
                center_x,
                weekday_columns,
            ),
            "raw_text": text,
            "bounding_box": box,
            "text_blocks": [block],
            "needs_review": True,
        })

    return candidates


def process_document(file_path):
    """
    Universal document-processing coordinator.

    Returns document classification, extracted events,
    grouped courses, metadata, and processing notes.
    """

    total_start = time.perf_counter()

    pages, metadata = load_document(file_path)

    print(
        f"[TIMING] Document loading: "
        f"{time.perf_counter() - total_start:.2f}s"
    )

    pages, metadata = load_document(file_path)
    
    print("\n========== NATIVE PDF DEBUG ==========")
    print("FILE TYPE:", metadata.get("file_type"))
    print("EMBEDDED WORDS EXISTS:", "embedded_words" in metadata)
    print("EMBEDDED WORDS COUNT:", len(metadata.get("embedded_words", [])))
    print("======================================\n")

    # --------------------------------------------------
    # NATIVE PDF TIMETABLE EXTRACTION
    # --------------------------------------------------

    if (
        metadata.get("file_type") == "pdf"
        and metadata.get("embedded_words")
    ):
        native_start = time.perf_counter()
        native_courses = {}
        asynchronous_courses = []
        page_results = []

        for page_index, words in enumerate(metadata["embedded_words"]):

            lines = get_pdf_text_lines(words)
            layout_result = detect_timetable_layout(lines)

            layout = layout_result["layout"]

            print(
                f"Page {page_index + 1}: "
                f"detected layout = {layout} "
                f"(confidence: {layout_result['confidence']})"
            )

            if layout == "weekly_grid":
                extracted = extract_weekly_grid(words)

            elif layout in ("day_grouped", "course_grouped"):
                extracted = extract_list_schedule(words, layout)

            else:
                print(f"Unsupported timetable layout: {layout}")
                break

            for course in extracted["courses"]:
                key = (
                    course.get("course_code"),
                    course.get("section_number"),
                    course.get("index_number"),
                    course["course_name"].casefold(),
                )

                if key not in native_courses:
                    native_courses[key] = {
                        **course,
                        "meetings": [],
                    }

                native_courses[key]["meetings"].extend(
                    course["meetings"]
                )

            for name in extracted["asynchronous_courses"]:
                if name not in asynchronous_courses:
                    asynchronous_courses.append(name)

            page_results.append({
                "page_number": page_index + 1,
                "layout": layout,
                "meeting_count": sum(
                    len(course["meetings"])
                    for course in extracted["courses"]
                ),
            })

        else:
            # All pages were successfully handled by the native parser.
            grouped_courses = list(native_courses.values())

            document_classification = classify_document(
                ocr_result={"text_blocks": []},
                metadata=metadata,
            )

            schedule = build_schedule(
                events=[],
                grouped_courses=grouped_courses,
                metadata=metadata,
                document_classification=document_classification,
            )

            schedule.asynchronous_courses = asynchronous_courses

            print(
                f"[TIMING] Native PDF parsing: "
                f"{time.perf_counter() - native_start:.2f}s"
            )

            print(
                f"[TIMING] TOTAL processing: "
                f"{time.perf_counter() - total_start:.2f}s"
            )

            return {
                "document_type": document_classification,
                "metadata": metadata,
                "pages": page_results,
                "events": [],
                "courses": grouped_courses,
                "schedule": schedule,
                "notes": schedule.notes,
            }
    
    print("\n--- EMBEDDED PDF WORDS ---")

    if metadata.get("embedded_words"):
        print(metadata["embedded_words"][0][:15])
    else:
        print("No embedded words found.")

    print("\n[PIPELINE] Native parser unavailable or unsupported.")
    print("[PIPELINE] Falling back to OCR.")

    ocr_start = time.perf_counter()

    ocr_engine = OCREngine()

    all_events = []
    all_ocr_blocks = []
    page_results = []
    notes = []

    for page_index, page in enumerate(pages):

        print(f"\nProcessing page {page_index + 1}/{len(pages)}")

        # 1. Preprocess
        processed = preprocess_image(page)

        # Both OCR and region detection use the same
        # enlarged coordinate space.
        enhanced_image = processed["enhanced"]
        enlarged_image = processed["enlarged_bgr"]

        # 2. Full-page OCR
        ocr_result = ocr_engine.extract_text(enhanced_image)

        text_blocks = ocr_result.get("text_blocks", [])

        all_ocr_blocks.extend(text_blocks)

        # 3. Detect weekday columns
        weekday_columns = detect_weekday_columns(
            text_blocks
        )

        # 4. Detect colored event regions
        regions, mask = detect_event_regions(
            enlarged_image
        )

        # 5. Assign OCR text to colored regions
        assigned_regions = assign_text_to_regions(
            regions,
            text_blocks,
        )

        # 6. Build candidates from colored regions
        candidates = build_event_candidates(
            assigned_regions,
            weekday_columns,
        )

        # 7. Preserve OCR text outside colored regions
        unassigned_candidates = build_unassigned_candidates(
            text_blocks,
            assigned_regions,
            weekday_columns,
        )

        candidates.extend(unassigned_candidates)

        if not regions:
            notes.append(
                f"Page {page_index + 1}: "
                "No colored event regions detected. "
                "OCR fallback candidates were used."
            )

        # 8. Parse and classify events
        events = process_event_candidates(candidates)

        # Mark fallback candidates for manual review.
        for event in events:
            if event.get("bounding_box") in [
                candidate["bounding_box"]
                for candidate in unassigned_candidates
            ]:
                event["needs_review"] = True

        all_events.extend(events)

        page_results.append({
            "page_number": page_index + 1,
            "weekday_columns": weekday_columns,
            "detected_region_count": len(regions),
            "ocr_block_count": len(text_blocks),
            "candidate_count": len(candidates),
            "event_count": len(events),
        })

    # 9. Classify the entire document.
    document_classification = classify_document(
        ocr_result={
            "text_blocks": all_ocr_blocks,
        },
        metadata=metadata,
    )

    # 10. Group repeated class meetings.
    courses = group_courses(all_events)

    # Build the validated final schedule.
    schedule = build_schedule(
        events=all_events,
        grouped_courses=courses,
        metadata=metadata,
        document_classification=document_classification,
    )

    # Include pipeline notes.
    schedule.notes.extend(notes)

    print(
        f"[TIMING] TOTAL processing: "
        f"{time.perf_counter() - total_start:.2f}s"
    )

    return {
        "document_type": document_classification,
        "metadata": metadata,
        "pages": page_results,
        "events": all_events,
        "courses": courses,
        "schedule": schedule,
        "notes": schedule.notes,
    }