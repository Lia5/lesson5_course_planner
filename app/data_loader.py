# data_loader.py — читаємо дані з CSV-файлів.
# Тільки цей файл знає, що дані лежать саме в CSV.

import csv
import math

from app.config import MAX_LECTURE_HOURS, MIN_LECTURE_HOURS, REQUIRED_COLUMNS
from app.exceptions import InvalidDataError, InvalidScheduleError
from app.validators import validate_schedule

# Помилки, через які рядок пропускаємо з попередженням
BAD_ROW_ERRORS = (ValueError, InvalidDataError, InvalidScheduleError)


def find_missing_columns(columns, required=REQUIRED_COLUMNS):
    """Повертає список обов'язкових стовпців, яких немає в columns (зберігає порядок)."""
    return [c for c in required if c not in columns]

def parse_number(text, label):
    """Перетворює текст на невід'ємне число або піднімає помилку з поясненням."""
    if text is None or text.strip() == "":
        raise ValueError(f"порожнє значення ({label})")
    try:
        number = float(text)
    except ValueError:
        raise ValueError(f"«{text}» не є числом ({label})") from None
    if not math.isfinite(number):
        raise ValueError(f"«{text}» не є звичайним числом ({label})")
    if number < 0:
        raise InvalidDataError(f"від'ємне число {text} ({label})")
    return number


def parse_lecture(row):
    """Один рядок lectures.csv -> словник. KeyError, якщо немає потрібного стовпця."""
    name = (row["назва"] or "").strip()
    if name == "":
        raise ValueError("порожня назва лекції")
    duration = parse_number(row["тривалість_год"], "тривалість")
    if not MIN_LECTURE_HOURS <= duration <= MAX_LECTURE_HOURS:
        raise InvalidDataError(
            f"тривалість {duration:g} год поза діапазоном "
            f"{MIN_LECTURE_HOURS}–{MAX_LECTURE_HOURS} год"
        )
    homework = parse_number(row["дз_год"], "дз")
    return {"name": name, "duration": duration, "homework": homework}


def parse_schedule(row):
    """Один рядок schedules.csv -> словник."""
    name = (row["назва"] or "").strip()
    if name == "":
        raise ValueError("порожня назва розкладу")
    days = parse_number(row["днів_на_тиждень"], "днів на тиждень")
    if not days.is_integer():
        raise InvalidScheduleError(f"кількість днів має бути цілою, а не {days:g}")
    days = int(days)
    hours = parse_number(row["годин_на_день"], "годин на день")
    validate_schedule(days, hours)
    return {"name": name, "days": days, "hours": hours}

def parse_stream(file, parse_row):
    """Застосовує parse_row до кожного рядка вже відкритого CSV."""
    items = []
    warnings = []
    # Рядок 1 — заголовок, тому дані починаються з рядка 2
    for line_number, row in enumerate(csv.DictReader(file), start=2):
        try:
            items.append(parse_row(row))
        except BAD_ROW_ERRORS as error:
            warnings.append(f"Пропущено рядок {line_number}: {error}")
    return items, warnings


def read_rows(source, parse_row):
    """Читає CSV (шлях до файлу або потік, наприклад StringIO) і застосовує parse_row."""
    if hasattr(source, "read"):
        return parse_stream(source, parse_row)
    # utf-8-sig прибирає службовий знак BOM, який додає Excel
    with open(source, encoding="utf-8-sig", newline="") as file:
        return parse_stream(file, parse_row)

def load_lectures(path):
    lectures, warnings = read_rows(path, parse_lecture)
    if not lectures:
        raise InvalidDataError("у файлі лекцій немає жодного коректного рядка")
    return lectures, warnings


def load_schedules(path):
    schedules, warnings = read_rows(path, parse_schedule)
    if not schedules:
        raise InvalidDataError("у файлі розкладів немає жодного коректного рядка")
    return schedules, warnings
