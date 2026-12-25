import csv
import json
from pathlib import Path


def get_items_generator(data):
    """Создадим генератор обработки входных данных.

    Args:
        data: Список для JSON или итератор для CSV.

    Returns:
        Генератор обработанных значений.
    """
    required_keys = ["id", "text"]

    for row in data:
        item: dict[str, str] = {}
        # Проверим наличие полей
        for key in required_keys:
            item[key] = row.get(key)
            if not item[key]:
                raise ValueError(f"Отсутствует поле {key}")
            else:
                # Очистим данные
                item[key] = item[key].strip()

        yield item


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

    try:
        # Parse JSON values
        json_path = datasets_dir / "requests.json"
        # Файл для тестирования пропущенных полей:
        # json_path = datasets_dir / "missing-field.json"

        parsed_json_items = parse_json(json_path)
        print(*parsed_json_items)  # TODO: Remove debug

        # Parse CSV values
        csv_path = datasets_dir / "requests.csv"
        parsed_csv_items = parse_csv(csv_path)
        print(*parsed_csv_items)  # TODO: Remove debug
    except ValueError:
        # TODO: Вывести понятное сообщение
        print("Ошибка в данных")
        # TODO: Вернуть exit code 1


if __name__ == "__main__":
    main()
