| Сценарий | Команда | Ожидаемый результат | Фактический результат | Код завершения | Статус |
| -------- | ------- | ------------------- | --------------------- | -------------- | ------ |
| Корректный JSON | `python3 src/main.py --input datasets/requests.json --output src/result.json` | Результат совпадает с datasets/expected-results.json по id | Результат совпадает с datasets/expected-results.json по id | `0` | PASS |
| Корректный CSV | `python3 src/main.py --input datasets/requests.csv --output src/result.json` | Результат совпадает с datasets/expected-results.json по id | Результат совпадает с datasets/expected-results.json по id | `0` | PASS |
| Отсутствующий входной файл | `python3 src/main.py --input datasets/missing-file.json --output src/result.json` | Получение ошибки "входной файл не найден" | `Ошибка: входной файл не найден` | `1` | PASS |
| Поврежденный JSON | `python3 src/main.py --input datasets/broken.json --output src/result.json` | Получение ошибки "json поврежден" | `Ошибка: json поврежден` | `1` | PASS |
| Отсутствующее поле text | `python3 src/main.py --input datasets/missing-field.json --output src/result.json` | Получение ошибки "отсутствует поле text" | `Ошибка: отсутствует поле text` | `1` | PASS |
