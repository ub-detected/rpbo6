import os
import shlex
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
REPORT = PROJECT / "artifacts" / "static-analysis.md"
CHECKS = (
    (
        "Black",
        (
            "black",
            "--workers",
            "1",
            "--check",
            "--diff",
            "src",
            "tests",
            "tools",
            "vulture_whitelist.py",
        ),
    ),
    ("Flake8", ("flake8", "src", "--extend-ignore=CCR001")),
    (
        "Когнитивная сложность",
        ("flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"),
    ),
    ("Pyrefly", ("pyrefly", "check", "--config", "pyrefly.toml")),
    ("Vulture", ("vulture", "src", "vulture_whitelist.py")),
    ("Bandit", ("bandit", "-r", "src")),
    ("pytest", ("pytest", "-q")),
)


def main() -> int:
    sections = []
    failed = []
    for number, (name, args) in enumerate(CHECKS, start=1):
        command = (sys.executable, "-m", *args)
        display = shlex.join(("python", "-m", *args))
        print(f"[{number}/{len(CHECKS)}] {display}", flush=True)
        result = subprocess.run(
            command,
            cwd=PROJECT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        output = result.stdout.rstrip()
        if output:
            print(output, flush=True)
        print(f"Код завершения: {result.returncode}", flush=True)
        if result.returncode:
            failed.append(name)
        sections.append(
            f"## {number}. {name}\n\n"
            f"Команда: `{display}`\n\n"
            f"Код завершения: **{result.returncode}**\n\n"
            f"~~~~text\n{output or '(нет вывода)'}\n~~~~\n"
        )

    status = (
        "Ошибки: " + ", ".join(failed) + "."
        if failed
        else "Все шесть проверок и pytest завершились с кодом 0."
    )
    report = "# Статический анализ и тесты\n\n" + status + "\n\n"
    report += "\n".join(sections)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(report, encoding="utf-8")

    if summary_path := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(summary_path).open("a", encoding="utf-8") as summary:
            summary.write(report)
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
