import csv
import json
from collections.abc import Iterable, Iterator
from pathlib import Path

type Item = dict[str, str]

CATEGORY_ACCESS = "access"
CATEGORY_BILLING = "billing"
CATEGORY_BUG = "bug"
CATEGORY_OTHER = "other"

PRIORITY_HIGH = "high"
PRIORITY_MEDIUM = "medium"
PRIORITY_LOW = "low"


def normalize(value: str) -> str:
    return value.lower().replace("ё", "е")


def get_category(text: str) -> str:
    category_keywords: dict[str, list[str]] = {
        CATEGORY_ACCESS: ["войти", "пароль", "нет доступа"],
        CATEGORY_BILLING: ["оплата", "счет", "тариф", "спис"],
        CATEGORY_BUG: ["ошибка", "не работает", "падает", "недоступен"],
    }

    for category, keywords in category_keywords.items():
        for keyword in keywords:
            if text.find(keyword) > -1:
                return category

    return CATEGORY_OTHER  # Fallback


def get_priority(text: str, category: str) -> str:
    critical_keywords: list[str] = ["срочно", "критично", "недоступен всем"]
    for keyword in critical_keywords:
        if text.find(keyword) > -1:
            return PRIORITY_HIGH

    if category in [CATEGORY_ACCESS, CATEGORY_BUG]:
        return PRIORITY_MEDIUM

    return PRIORITY_LOW


def route_request(item: Item) -> Item:
    text = item.get("text", "")
    category = get_category(text)
    return {
        "id": item.get("id", ""),
        "category": category,
        "priority": get_priority(text, category),
    }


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
            # Проверяем наличие поля
            if key not in row:
                raise ValueError(f"Отсутствует поле {key}")
            # Проверяем содержимое поля
            trimmed = row.get(key, "").strip()
            if not len(trimmed):
                raise ValueError(f"Поле {key} пусто")
            # Нормализуем содержимое поля
            item[key] = normalize(trimmed)

        yield item


def load_json_data(file):
    return json.load(file)


def load_csv_data(file) -> csv.DictReader:
    return csv.DictReader(file)


def parse_file(path: Path) -> Iterator[Item]:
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

        # Важно: генератор должен быть использован внутри context manager
        generator = get_items_generator(data)

        for item in generator:
            yield route_request(item)


def main() -> None:
    # root_dir = Path(__file__).resolve().parent.parent
    # TODO: Get filepath from input parameters

    try:
        # TODO: use `parse_file(json_path)` to parse data from a file
        pass  # TODO: put the next stage code here
    except ValueError:
        # TODO: Вывести понятное сообщение
        # TODO: Вернуть exit code 1
        pass


if __name__ == "__main__":
    main()
