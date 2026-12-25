import csv
import json
from pathlib import Path


def get_items_generator(data):
    for item in data:
        yield {
            "id": item.get("id").strip(),
            "text": item.get("text").strip(),
        }


def parse_json(path: Path) -> list[dict[str, str]]:
    # TODO: Вынести открытие файла в main
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
        generator = get_items_generator(data)
        return list(generator)

    return []  # Fallback


def parse_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as file:
        iterator = csv.DictReader(file)
        generator = get_items_generator(iterator)
        return list(generator)


def main():
    root_dir = Path(__file__).resolve().parent.parent
    datasets_dir = root_dir / "datasets"

    # Parse JSON values
    json_path = datasets_dir / "requests.json"
    parsed_json_items = parse_json(json_path)
    print(*parsed_json_items)  # TODO: Remove debug

    # Parse CSV values
    csv_path = datasets_dir / "requests.csv"
    parsed_csv_items = parse_csv(csv_path)
    print(*parsed_csv_items)  # TODO: Remove debug


if __name__ == "__main__":
    main()
