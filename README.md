# ДЗ 6. Статический анализ и CI

Для запуска нужны Python 3.11 и Java 21. JAR-файлы учебного сервера лежат в `server/`. Pytest запускает сервер во временной папке на свободном порту и останавливает его после тестов.

## Локальный запуск

Из корня проекта:

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-analysis.txt
python tools/run_checks.py
```

Скрипт последовательно запускает Black, Flake8, проверку когнитивной сложности, Pyrefly, Vulture, Bandit и pytest. Результат записывается в `artifacts/static-analysis.md`. [Сохранённый локальный прогон](reports/factual-local.md) и [разбор исправлений](reports/analysis.md) лежат в `reports/`.

## GitHub и сдача

1. Создать пустой публичный репозиторий и записать его адрес одной строкой в `GitHubURL.txt`.
2. Загрузить содержимое проекта в корень репозитория, включая скрытый каталог `.github`. При первом push GitHub Actions запустит проверки.
3. Открыть вкладку **Actions** → **Static analysis** и проверить статус. Отчёт виден в сводке запуска и в файле **static-analysis-report** в разделе **Artifacts**.
4. Собрать ZIP из проекта с заполненным `GitHubURL.txt`. Если проект уже закоммичен, архив можно пересобрать командой из его корня:

```sh
git archive --format=zip --prefix=hse-qa-task6/ --output=../task6-static-analysis.zip HEAD
```
