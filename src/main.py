import csv
import json
from collections.abc import Iterable, Iterator
from pathlib import Path

type Item = dict[str, str]


def get_items_generator(data: Iterable[Item]) -> Iterator[Item]:
    """Создадим генератор обработки входных данных.

    Args:
        data: Список для JSON или итератор для CSV.

    Returns:
        Генератор обработанных значений.
    """
    required_keys = ["id", "text"]

    for row in data:
        item: Item = {}
        # Проверим наличие полей
        for key in required_keys:
            item[key] = row.get(key, "").strip()
            if not item[key] or not len(item[key]):
                raise ValueError(f"Отсутствует поле {key}")

        yield item


def load_json_data(file):
    return json.load(file)


def load_csv_data(file) -> csv.DictReader:
    return csv.DictReader(file)


def parse_file(path: Path) -> list[Item]:
    if not path.exists():
        raise ValueError("Файл не найден")

    with path.open("r", encoding="utf-8") as file:
        file_extension = path.suffix.lower()
        match file_extension:
            case ".csv":
                data = load_csv_data(file)
            case ".json":
                data = load_json_data(file)
            case _:
                raise ValueError(
                    f"Неподдерживаемый формат файла {file_extension}"
                )

        if not data:
            raise ValueError("Данные отсутствуют")

        generator = get_items_generator(data)
        return list(generator)

    return []  # Fallback


def main() -> None:
    root_dir = Path(__file__).resolve().parent.parent
    datasets_dir = root_dir / "datasets"

    try:
        # Parse JSON values
        json_path = datasets_dir / "requests.json"
        # Файл для тестирования пропущенных полей, TODO: убрать
        # json_path = datasets_dir / "missing-field.json"
        # json_path = datasets_dir / ".gitkeep"

        parsed_json_items = parse_file(json_path)
        print(*parsed_json_items)  # TODO: Remove debug

        # Parse CSV values
        csv_path = datasets_dir / "requests.csv"
        parsed_csv_items = parse_file(csv_path)
        print(*parsed_csv_items)  # TODO: Remove debug
    except ValueError as exc:
        # TODO: Вывести понятное сообщение
        print(f"Ошибка: {str(exc).lower()}")
        # TODO: Вернуть exit code 1


if __name__ == "__main__":
    main()
