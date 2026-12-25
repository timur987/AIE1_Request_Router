import csv
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Request:
    id: int
    text: str


def get_json_generator(file):
    data = json.load(file)
    for item in data:
        yield Request(item.get("id"), item.get("text"))


def parse_json(path: Path) -> list[Request]:
    # TODO: Вынести открытие файла в main
    with path.open("r", encoding="utf-8") as file:
        generator = get_json_generator(file)
        # TODO: вынести проход по генератору в main
        return list(generator)

    return []  # Fallback


def get_csv_generator(file):
    iterator = csv.DictReader(file)
    for row in iterator:
        yield Request(row.get("id"), row.get("text"))


def parse_csv(path: Path) -> list[Request]:
    with path.open("r", encoding="utf-8") as file:
        generator = get_csv_generator(file)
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
