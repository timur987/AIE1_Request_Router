## AIE1 Request Router

Программа читает обращения пользователей и проставляет категорию и приоритет.
Для запуска необходим Python 3. Поддерживаемые форматы: JSON и CSV. Результат обработки записывается в выходной файл.

Входные заявки должны содержать поля:
- id;
- text.

Выходные результаты содержат колонки:
- id;
- category;
- priority.

### Как запустить?

Для получения помощи по использованию программы:
```bash
python3 src/main.py --help
```

Для обработки файла JSON:
```bash
python3 src/main.py --input datasets/requests.json --output src/result.json
```

Для обработки файла CSV:
```bash
python3 src/main.py --input datasets/requests.csv --output src/result.json
```

### Статистика по категориям

Для вывода статистики в stdout можно использовать ключ `--stats`, например:
```bash
python3 src/main.py --input datasets/requests.json --output src/result.json --stats
```
