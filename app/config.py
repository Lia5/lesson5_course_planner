# config.py налаштування: де лежать файли і сталі числа.

from pathlib import Path

# config.py лежить у папці app, тому корінь проєкту — на одну папку вище. Так програма знаходить дані, звідки б її не запустили.
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LECTURES_FILE = DATA_DIR / "lectures.csv"
SCHEDULES_FILE = DATA_DIR / "schedules.csv"

# Повторний перегляд + конспект = 1.2 * тривалість лекції
REVIEW_COEFFICIENT = 1.2

# Допустима тривалість лекції, годин
MIN_LECTURE_HOURS = 1
MAX_LECTURE_HOURS = 2

# Обмеження для розкладу навчання
MAX_DAYS_PER_WEEK = 7
MAX_HOURS_PER_DAY = 24

REQUIRED_COLUMNS = {"назва", "тривалість_год", "дз_год"}
APP_FILE = str(Path(__file__).resolve().parent.parent / "streamlit_app.py")