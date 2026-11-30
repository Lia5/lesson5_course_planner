# exceptions.py — власні винятки програми.


class InvalidDataError(Exception):
    """Некоректне значення в рядку даних (від'ємне, поза діапазоном, немає лекцій)."""


class InvalidScheduleError(Exception):
    """Некоректний розклад навчання (днів не від 1 до 7, годин не від 0 до 24)."""
