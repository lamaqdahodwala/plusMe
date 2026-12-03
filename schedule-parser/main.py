import sys
import json

from parser import extract_schedule


def main():

    if len(sys.argv) < 2:
        print("Usage: python main.py <schedule_file>")
        return

    file_path = sys.argv[1]

    print(f"Parsing schedule: {file_path}")

    try:
        result = extract_schedule(file_path)

        output = result.model_dump()

        print("\nExtracted Schedule:\n")

        print(json.dumps(
            output,
            indent=4
        ))

    except Exception as error:
        print(f"Parsing failed: {error}")


if __name__ == "__main__":
    main()