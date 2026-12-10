# Статический анализ и тесты

Все шесть проверок и pytest завершились с кодом 0.

## 1. Black

Команда: `python -m black --workers 1 --check --diff src tests tools vulture_whitelist.py`

Код завершения: **0**

~~~~text
All done! ✨ 🍰 ✨
19 files would be left unchanged.
~~~~

## 2. Flake8

Команда: `python -m flake8 src --extend-ignore=CCR001`

Код завершения: **0**

~~~~text
(нет вывода)
~~~~

## 3. Когнитивная сложность

Команда: `python -m flake8 src --select=CCR001 --max-cognitive-complexity=7`

Код завершения: **0**

~~~~text
(нет вывода)
~~~~

## 4. Pyrefly

Команда: `python -m pyrefly check --config pyrefly.toml`

Код завершения: **0**

~~~~text
 INFO Checking project configured at `pyrefly.toml`
 INFO 0 errors
~~~~

## 5. Vulture

Команда: `python -m vulture src vulture_whitelist.py`

Код завершения: **0**

~~~~text
(нет вывода)
~~~~

## 6. Bandit

Команда: `python -m bandit -r src`

Код завершения: **0**

~~~~text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.11.16
Run started:2026-12-10 09:45:06.284036+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 513
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
~~~~

## 7. pytest

Команда: `python -m pytest -q`

Код завершения: **0**

~~~~text
........................................................................ [ 91%]
.......                                                                  [100%]
79 passed in 5.61s
~~~~
