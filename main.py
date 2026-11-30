# main.py — точка входу. Запуск: python main.py
# main.py лише з'єднує частини: дані -> розрахунки -> звіт.

from datetime import date
from pathlib import Path

from app.config import LECTURES_FILE, SCHEDULES_FILE
from app.data_loader import load_lectures, load_schedules
from app.exceptions import InvalidDataError, InvalidScheduleError
from app.report import make_result, make_summary, make_table
from app.services import build_plan, compare_schedules, course_total_hours


def ask_number(question, cast, example):
    """Питає число, доки людина не введе правильне. cast — int або float."""
    while True:
        answer = input(question).strip().replace(",", ".")
        try:
            return cast(answer)
        except ValueError:
            print(f"Будь ласка, введіть число, наприклад {example}.")


def ask_schedule(schedules):
    """Людина обирає готовий розклад або вводить свої числа."""
    while True:
        choice = ask_number("\nОберіть номер розкладу (0 — ввести свої числа): ", int, 2)
        if 0 <= choice <= len(schedules):
            break
        print("Такого номера немає в списку.")

    if choice == 0:
        days = ask_number("Скільки днів на тиждень? ", int, 5)
        hours = ask_number("Скільки годин на день? ", float, 1.5)
        return "Власний розклад", days, hours

    schedule = schedules[choice - 1]
    return schedule["name"], schedule["days"], schedule["hours"]


def run():
    # 1. Читаємо дані (FileNotFoundError і KeyError ловить main)
    lectures, lecture_warnings = load_lectures(LECTURES_FILE)
    schedules, schedule_warnings = load_schedules(SCHEDULES_FILE)

    # 2. Показуємо попередження про пропущені рядки і підсумок по курсу
    print("ПЛАНУВАЛЬНИК КУРСУ PYTHON\n")
    for warning in lecture_warnings + schedule_warnings:
        print(warning)
    if lecture_warnings or schedule_warnings:
        print()
    total = course_total_hours(lectures)
    print(make_summary(len(lectures), total))

    # 3. Порівняльна таблиця для всіх готових розкладів
    start = date.today()
    print()
    print(make_table(compare_schedules(schedules, total, start)))

    # 4. Людина обирає розклад; якщо він некоректний — питаємо ще раз
    while True:
        name, days, hours = ask_schedule(schedules)
        try:
            plan = build_plan(name, days, hours, total, start)
        except InvalidScheduleError as error:
            print(f"Некоректний розклад: {error}. Спробуйте ще раз.")
        except ZeroDivisionError:
            print("За 0 годин на тиждень курс ніколи не закінчиться. Спробуйте ще раз.")
        else:
            break

    # 5. Друкуємо результат
    print()
    print(make_result(plan, total))


def main():
    try:
        run()
    except FileNotFoundError as error:
        print(f"Не знайдено файл «{Path(error.filename).name}». Перевірте, що він лежить у папці data.")
    except KeyError as error:
        print(f"У файлі даних немає стовпця {error}. Перевірте перший рядок CSV.")
    except InvalidDataError as error:
        print(f"Помилка в даних: {error}.")
    except (EOFError, KeyboardInterrupt):
        print("\nВведення перервано.")


# Цей рядок запускає main(), лише коли ми запускаємо саме цей файл
if __name__ == "__main__":
    main()
