import argparse
import csv
import json
import os
import sys
from collections import defaultdict
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path

Item = dict[str, str]
Arguments = dict[str, str]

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


def prepare_items_generator(data: Iterable[Item]) -> Iterator[Item]:
    """Создадим генератор подготовки входных данных.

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
            trimmed = str(row.get(key, "")).strip()
            if not len(trimmed):
                raise ValueError(f"Поле {key} пусто")
            # Нормализуем содержимое поля
            item[key] = normalize(trimmed)

        yield item


def load_json_data(path: Path):
    with path.open("r", encoding="utf-8") as file:
        try:
            data = json.load(file)
            if (
                not isinstance(data, list)
                or not all(isinstance(r, dict) for r in data)
            ):
                raise ValueError("Данные не являются списком словарей")
            yield from data
        except json.JSONDecodeError:
            raise ValueError("JSON поврежден")


def load_csv_data(path: Path):
    with path.open("r", encoding="utf-8") as file:
        data = csv.DictReader(file)
        yield from data


def parse_file(path: Path) -> Iterator[Item]:
    file_extension = path.suffix.lower()
    match file_extension:
        case ".csv":
            data = load_csv_data(path)
        case ".json":
            data = load_json_data(path)
        case _:
            raise ValueError(
                f"Неподдерживаемый формат файла {file_extension}"
            )

    return data


def route_data(
    data: Iterable[Item],
    counter: defaultdict[str, int],
) -> Iterator[Item]:
    for item in prepare_items_generator(data):
        routed_item = route_request(item)

        # Prepare category stats
        category = routed_item.get("category")
        if category is not None:
            counter[category] += 1

        yield routed_item


def get_args() -> Arguments:
    parser = argparse.ArgumentParser(
        description="Process requests provided as CSV and JSON files.",
        epilog=(
            "Example: python3 src/main.py "
            "--input datasets/requests.json "
            "--output src/result.json"
        ),
    )

    arguments = {
        "input": "path to an input file",
        "output": (
            "path to an output file "
            "(an existing file will be rewritten)"
        ),
    }
    for argument, description in arguments.items():
        parser.add_argument(
            f"--{argument}",
            help=description,
            required=True,
            metavar="FILE",
        )

    parser.add_argument(
        "--stats",
        help="Показать статистику по категориям",
        action="store_true",
        required=False,
    )

    args = parser.parse_args()
    result: Arguments = {}
    for argument in ["input", "output"]:
        result[argument] = getattr(args, argument, "")

    if getattr(args, "stats", False):
        result["stats"] = "stats"

    return result


def write_items(generator: Iterator[Item], path: Path) -> None:
    data = list(generator)
    if not data:
        raise ValueError("Нет данных для записи")

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file)


def get_input_path(input_path_value: str) -> Path:
    """Проверить доступ ко входному файлу

    Args:
        input_path_value: Путь к входному файлу

    Returns:
        Значение пути (Path) к входному файлу
    """
    input_path = Path(input_path_value)
    if input_path.exists():
        if not input_path.is_file():
            raise ValueError("Входной путь не является файлом")
        can_read = os.access(input_path, os.R_OK)
        if not can_read:
            raise ValueError("Нет доступа к входному файлу")
    else:
        raise ValueError("Входной файл не найден")
    return input_path


def get_output_path(output_path_value: str) -> Path:
    """Проверить доступ к выходному файлу

    Args:
        input_path_value: Путь к выходному файлу

    Returns:
        Значение пути (Path) к выходному файлу
    """
    output_path = Path(output_path_value)
    if output_path.exists():
        if output_path.is_dir():
            raise ValueError("Выходной путь указывает на папку")
        can_write = os.access(output_path, os.W_OK)
        if not can_write:
            raise ValueError("Выходной файл недоступен для чтения")
    else:
        parent = output_path.parent
        can_create = parent.is_dir() and os.access(parent, os.W_OK | os.X_OK)
        if not can_create:
            raise ValueError("Невозможно создать выходной файл")
    return output_path


@contextmanager
def manage_categories(show_stats: bool):
    """Бонусное задание - вывод статистики по категориям."""
    counter: defaultdict[str, int] = defaultdict(int)
    yield counter
    if show_stats and len(counter):
        print("Обработанные запросы по категориям:")
        for category, count in counter.items():
            print(f"- {category}: {count}")


def main() -> None:
    args = get_args()
    input_path_value = args.get("input", "")
    output_path_value = args.get("output", "")
    show_stats = len(args.get("stats", "")) > 0

    try:
        input_path = get_input_path(input_path_value)
        output_path = get_output_path(output_path_value)

        data = parse_file(input_path)
        with manage_categories(show_stats) as counter:
            routed_data = route_data(data, counter)
            write_items(routed_data, output_path)
    except ValueError as exc:
        print(f"Ошибка: {str(exc).lower()}")
        sys.exit(1)
    except OSError as exc:
        print(
            f"Ошибка: не удалось прочитать или записать файл ({exc.strerror})"
            )
        sys.exit(1)


if __name__ == "__main__":
    main()
