from app.config import MAX_DAYS_PER_WEEK, MAX_HOURS_PER_DAY
from app.exceptions import InvalidScheduleError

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