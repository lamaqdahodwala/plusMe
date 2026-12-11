
import json
from pathlib import Path

from app.pipeline import process_document


def main():

    file_path = (
        "dataset/raw/images/"
        "528560125_777765724756524_866849540196552192_n.png"
    )

    result = process_document(file_path)

    print("\nVALIDATED FINAL SCHEDULE")

    print(
        result["schedule"].model_dump_json(
            indent=2
        )
    )

    print("\nDOCUMENT CLASSIFICATION")
    print(
        json.dumps(
            result["document_type"],
            indent=2,
            ensure_ascii=False,
        )
    )

    print("\nPAGE RESULTS")

    for page in result["pages"]:
        print(page)

    print("\nEXTRACTED EVENTS")

    for event in result["events"]:
        print(json.dumps(
            event,
            indent=2,
            ensure_ascii=False,
        ))

    print("\nGROUPED COURSES")

    for course in result["courses"]:
        print(json.dumps(
            course,
            indent=2,
            ensure_ascii=False,
        ))

    print("\nPROCESSING NOTES")

    for note in result["notes"]:
        print("-", note)

    # Convert the Pydantic schedule into a dictionary.
    output = {
        **result,
        "schedule": result["schedule"].model_dump(),
    }

    output_path = Path(
        "dataset/processed/pipeline_output.json"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print("\nVALIDATED FINAL SCHEDULE")

    print(
        json.dumps(
            output["schedule"],
            indent=2,
            ensure_ascii=False,
        )
    )

    print(f"\nSaved output to {output_path}")


if __name__ == "__main__":
    main()
