# report.py — як результат побачить людина: збираємо текст.


def fmt(number):
    """4.0 -> '4', 1.5 -> '1.5'."""
    return f"{number:g}"


def weeks_word(count):
    """Правильна форма слова: 1 тиждень, 2 тижні, 5 тижнів."""
    if count % 10 == 1 and count % 100 != 11:
        return "тиждень"
    if 2 <= count % 10 <= 4 and not 12 <= count % 100 <= 14:
        return "тижні"
    return "тижнів"


def make_summary(lectures_count, total):
    lines = [
        f"Лекцій у плані: {lectures_count}",
        f"Усього годин на курс: {fmt(total)} год",
    ]
    return "\n".join(lines)


def make_table(plans):
    """Порівняльна таблиця всіх розкладів, пронумерована (її ж використовуємо як меню)."""
    lines = ["Скільки триватиме курс за різної інтенсивності:", ""]
    lines.append(f"{'№':<3}{'Розклад':<24}{'год/тиж':>8}{'Тижнів':>9}  Завершення")
    lines.append("-" * 60)
    for number, plan in enumerate(plans, start=1):
        if plan["weeks"] is None:
            weeks, finish = "—", "—"
        else:
            weeks, finish = str(plan["weeks"]), plan["finish"].strftime("%d.%m.%Y")
        lines.append(
            f"{number:<3}{plan['name']:<24}{fmt(plan['per_week']):>8}{weeks:>9}  {finish}"
        )
    return "\n".join(lines)


def make_result(plan, total):
    weeks = plan["weeks"]
    lines = [
        f"Розклад: {plan['name']} "
        f"({plan['days']} дн. × {fmt(plan['hours'])} год = {fmt(plan['per_week'])} год/тиждень)",
        "-" * 40,
        f"Усього годин: {fmt(total)} год",
        f"Тривалість: {weeks} {weeks_word(weeks)}",
        f"Орієнтовна дата завершення: {plan['finish'].strftime('%d.%m.%Y')}",
    ]
    return "\n".join(lines)
