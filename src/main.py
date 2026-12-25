# import csv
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
        request = Request(item.get("id"), item.get("text"))
        yield request


def parse_json(path: Path) -> list[Request]:
    # TODO: Вынести открытие файла в main
    with path.open("r", encoding="utf-8") as file:
        generator = get_json_generator(file)
        # TODO: вынести проход по генератору в main
        return list(generator)

    return []  # Fallback


def main():
    json_path = Path(__file__).resolve().parent.parent
    json_path /= "datasets/requests.json"

    parsed_json_items = parse_json(json_path)
    print(*parsed_json_items)


if __name__ == "__main__":
    main()
