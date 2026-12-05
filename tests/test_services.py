# Запуск з папки проєкту: python -m pytest -q
from datetime import date

import pytest

from app.data_loader import load_lectures, find_missing_columns
from app.exceptions import InvalidScheduleError
from app.services import (
    course_total_hours,
    finish_date,
    lecture_total_hours,
    weeks_to_finish,
)
from app.validators import validate_schedule
from app.report import weeks_word

# декоратор
@pytest.mark.parametrize(
    "count, expected",
    [
        (1, "тиждень"),
        (2, "тижні"),
        (4, "тижні"),
        (5, "тижнів"),
        (11, "тижнів"),
        (12, "тижнів"),
        (14, "тижнів"),
        (21, "тиждень"),
        (22, "тижні"),
        (25, "тижнів"),
        (111, "тижнів"),
    ],
)
def test_weeks_word(count, expected):
    assert weeks_word(count) == expected

def test_missing_columns_detected():
    assert find_missing_columns(["назва", "дз_год"]) == ["тривалість_год"]

def test_no_missing_columns():
    assert find_missing_columns(["назва", "тривалість_год", "дз_год"]) == []

def test_lecture_hours():
    # 2 + 2 * 1.2 + 3 = 7.4
    assert lecture_total_hours(2, 3) == pytest.approx(7.4)

def test_course_total():
    lectures = [
        {"name": "a", "duration": 1, "homework": 3},    # 5.2
        {"name": "b", "duration": 2, "homework": 3},    # 7.4
    ]
    assert course_total_hours(lectures) == pytest.approx(12.6)

def test_weeks_are_rounded_up():
    assert weeks_to_finish(43, 8) == 6


def test_zero_hours_per_week():
    with pytest.raises(ZeroDivisionError):
        weeks_to_finish(43, 0)

def test_finish_date():
    # 14 годин при 7 год/тиждень = 2 тижні = 14 днів
    assert finish_date(date(2026, 1, 1), 14, 7) == date(2026, 1, 15)

def test_invalid_days():
    with pytest.raises(InvalidScheduleError):
        validate_schedule(8, 2)

def test_bad_rows_are_skipped(tmp_path):
    csv_file = tmp_path / "lectures.csv"
    csv_file.write_text(
        "назва,тривалість_год,дз_год\n"
        "Добра,1.5,3\n"
        "Порожнє дз,1,\n"
        "Текст,abc,3\n"
        "Мінус,-2,3\n",
        encoding="utf-8",
    )
    lectures, warnings = load_lectures(csv_file)
    assert len(lectures) == 1
    assert len(warnings) == 3
