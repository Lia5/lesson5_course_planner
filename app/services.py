# services.py — усі розрахунки.
# Тут немає print і input: функції отримують дані й повертають результат.

import math
from datetime import timedelta

from app.config import MAX_DAYS_PER_WEEK, MAX_HOURS_PER_DAY, REVIEW_COEFFICIENT
from app.exceptions import InvalidScheduleError


def lecture_total_hours(duration, homework):
    """Години на одну лекцію: сама лекція + перегляд з конспектом + дз."""
    return duration + duration * REVIEW_COEFFICIENT + homework


def course_total_hours(lectures):
    """Години на весь курс (сума по всіх коректних лекціях)."""
    total = 0
    for lecture in lectures:
        total += lecture_total_hours(lecture["duration"], lecture["homework"])
    return round(total, 2)


def validate_schedule(days, hours):
    """Перевіряє розклад. Якщо він некоректний — піднімає InvalidScheduleError."""
    if not 1 <= days <= MAX_DAYS_PER_WEEK:
        raise InvalidScheduleError(
            f"днів на тиждень має бути від 1 до {MAX_DAYS_PER_WEEK}, а не {days}"
        )
    if not 0 <= hours <= MAX_HOURS_PER_DAY:
        raise InvalidScheduleError(
            f"годин на день має бути від 0 до {MAX_HOURS_PER_DAY}, а не {hours:g}"
        )


def hours_per_week(days, hours):
    """Скільки годин на тиждень вчиться людина."""
    return days * hours


def weeks_to_finish(total, per_week):
    """За скільки тижнів закінчиться курс (округлення вгору).
    Якщо per_week == 0, Python сам підніме ZeroDivisionError.
    """
    return math.ceil(round(total / per_week, 6))


def finish_date(start, total, per_week):
    """Орієнтовна дата завершення: початок + (години / години на тиждень) × 7 днів."""
    days_needed = math.ceil(round(total / per_week * 7, 6))
    return start + timedelta(days=days_needed)


def build_plan(name, days, hours, total, start):
    """Збирає результат для одного розкладу.
    Може підняти InvalidScheduleError або ZeroDivisionError — їх ловить той, хто викликає.
    """
    validate_schedule(days, hours)
    per_week = hours_per_week(days, hours)
    return {
        "name": name,
        "days": days,
        "hours": hours,
        "per_week": per_week,
        "weeks": weeks_to_finish(total, per_week),
        "finish": finish_date(start, total, per_week),
    }


def compare_schedules(schedules, total, start):
    """Рахує план для кожного розкладу зі списку (для порівняльної таблиці)."""
    plans = []
    for schedule in schedules:
        try:
            plan = build_plan(schedule["name"], schedule["days"], schedule["hours"], total, start)
        except ZeroDivisionError:
            # 0 годин на тиждень: курс ніколи не закінчиться — лишаємо порожні значення
            plan = {
                "name": schedule["name"],
                "days": schedule["days"],
                "hours": schedule["hours"],
                "per_week": 0,
                "weeks": None,
                "finish": None,
            }
        plans.append(plan)
    return plans
