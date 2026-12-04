from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st
import io

from app.config import LECTURES_FILE, SCHEDULES_FILE, REVIEW_COEFFICIENT, REQUIRED_COLUMNS
from app.data_loader import load_lectures, load_schedules, find_missing_columns
from app.exceptions import InvalidDataError, InvalidScheduleError
from app.report import fmt, weeks_word
from app.services import build_plan, compare_schedules, course_total_hours, lecture_total_hours

st.set_page_config(page_title="Планувальник курсу Python", page_icon="📚", layout="wide")
st.title("Планувальник курсу Python")
st.info(
  "Оберіть лекції та дату початку в бічній панелі, вкажіть свій розклад (скільки днів на тиждень і годин на день) і подивіться, коли ви закінчите курс.  \n"
  "Нижче його можна порівняти з готовими розкладами."
)

# ---------- 1. Читаємо дані; помилки показуємо на сторінці, а не traceback ----------
st.sidebar.header("Джерело даних")
uploaded_file = st.sidebar.file_uploader("Завантажити власний CSV з лекціями", type=["csv"], help="Очікувані стовпці: назва, тривалість_год, дз_год")

try:
  if uploaded_file is not None:
    # Читаємо завантажений файл для перевірки стовпців
    content = uploaded_file.getvalue().decode("utf-8-sig")
    df_check = pd.read_csv(io.StringIO(content))
    missing_cols = find_missing_columns(df_check.columns)
    if missing_cols:
      st.error(
        f"У завантаженому CSV бракує обов'язкових стовпців: **{', '.join(missing_cols)}**. "
        f"Очікуються: {', '.join(REQUIRED_COLUMNS)}."
      )
      st.stop()

    # Передаємо текстовий потік у вашу функцію завантаження
    lectures, lecture_warnings = load_lectures(io.StringIO(content))
  else:
    lectures, lecture_warnings = load_lectures(LECTURES_FILE)
  schedules, schedule_warnings = load_schedules(SCHEDULES_FILE)
except FileNotFoundError as error:
  missing_name = Path(error.filename).name if error.filename else "файл даних"
  st.error(
    f"Не знайдено файл «{missing_name}». \n Перевірте, що він лежить у папці data."
  )
  st.stop()
except (pd.errors.EmptyDataError, pd.errors.ParserError):
  st.error("Не вдалося прочитати CSV. Файл має бути непорожнім, зі стовпцями через кому.")
  st.stop()
except UnicodeDecodeError:
  st.error("Не вдалося прочитати CSV: збережіть файл у кодуванні UTF-8.")
  st.stop()
except KeyError as error:
  st.error(f"У файлі даних немає стовпця {error}. Перевірте перший рядок CSV.")
  st.stop()
except InvalidDataError as error:
  st.error(f"Помилка в даних: {error}.")
  st.stop()
except InvalidScheduleError as error:
  st.error(f"Помилка в розкладах: {error}.")
  st.stop()

# Показуємо попередження про пропущені рядки ----------
skipped = lecture_warnings + schedule_warnings
if skipped:
  with st.expander(f"⚠️ Пропущено рядків у даних: {len(skipped)}"):
    for message in skipped:
      st.warning(message)

# ---------- 2. Бічна панель: фільтри ----------
st.sidebar.header("Фільтри")
lecture_names = [lecture["name"] for lecture in lectures]
chosen_names = st.sidebar.multiselect("Оберіть лекції", lecture_names, default=lecture_names)
start = st.sidebar.date_input("Дата початку навчання", value=date.today())

st.sidebar.subheader("Власний розклад")
days = st.sidebar.number_input("Скільки днів на тиждень?", min_value=1, max_value=7, value=5)
hours = st.sidebar.number_input("Скільки годин на день?", min_value=0.5, max_value=24.0, value=1.5, step=0.5, format="%.1f")

schedule_names = [schedule["name"] for schedule in schedules]
compare_names = st.sidebar.multiselect(
  "Готові розклади для порівняння", schedule_names, default=schedule_names
)

# ---------- 3. Застосовуємо фільтри ----------
selected = [lecture for lecture in lectures if lecture["name"] in chosen_names]
if not selected:
  st.warning("Не обрано жодної лекції. Оберіть хоча б одну в бічній панелі.")
  st.stop()

total = course_total_hours(selected)

try:
  my_plan = build_plan("Власний розклад", days, hours, total, start)
except InvalidScheduleError as error:
  st.error(f"Некоректний розклад: {error}.")
  st.stop()
except ZeroDivisionError:
  st.error("За 0 годин на тиждень курс ніколи не закінчиться. Збільште дні або години.")
  st.stop()

# ---------- 4. Показники ----------
has_plan_result = my_plan["weeks"] is not None and my_plan["finish"] is not None

col1, col2, col3, col4 = st.columns(4)
col1.metric("Лекцій у плані", len(selected))
col2.metric("Годин на весь курс", fmt(total))
col3.metric("Тривалість курсу", f"{my_plan['weeks']} {weeks_word(my_plan['weeks'])}" if has_plan_result else "—")
col4.metric("Орієнтовне завершення", my_plan["finish"].strftime("%d.%m.%Y") if has_plan_result else "—")
st.caption(
  f"Власний розклад: {my_plan['days']} дн. × {fmt(my_plan['hours'])} год = "
  f"{fmt(my_plan['per_week'])} год на тиждень."
)

# ---------- 5. Таблиці й графік ----------
chosen_schedules = [s for s in schedules if s["name"] in compare_names]
plans = compare_schedules(chosen_schedules, total, start) + [my_plan]
tab_compare, tab_lectures = st.tabs(["Порівняння розкладів", "Лекції"])
with tab_compare:
  rows = []
  for plan in plans:
    has_result = plan["weeks"] is not None and plan["finish"] is not None
    rows.append(
      {
        "Розклад": plan["name"],
        "Днів на тиждень": plan["days"],
        "Годин на день": fmt(plan["hours"]),
        "Годин на тиждень": fmt(plan["per_week"]),
        "Тривалість курсу": f"{plan['weeks']} {weeks_word(plan['weeks'])}" if has_result else "—",
        "Орієнтовне завершення": plan["finish"].strftime("%d.%m.%Y") if has_result else "—",
      }
    )
  st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
    column_config={
      "Днів на тиждень": st.column_config.NumberColumn(
        "Днів на тиждень",
        format="%d",
        alignment="left",
      ),
    },
  )
  chart_data = pd.DataFrame(
    [{"Розклад": p["name"], "Тижнів": p["weeks"]} for p in plans if p["weeks"] is not None]
  )
  st.subheader("Скільки тижнів триватиме курс")
  st.bar_chart(chart_data, x="Розклад", y="Тижнів")

with tab_lectures:
  lecture_rows = [
    {
      "Назва лекції": lecture["name"],
      "Тривалість (год)": fmt(lecture["duration"]),
      "Перегляд і конспект, год": fmt(round(lecture["duration"] * REVIEW_COEFFICIENT, 2)),
      "Домашнє завдання (год)": fmt(lecture["homework"]),
      "Разом (год)": fmt(round(lecture_total_hours(lecture["duration"], lecture["homework"]), 2)),
    }
    for lecture in selected
  ]
  st.dataframe(pd.DataFrame(lecture_rows), hide_index=True, width="stretch")
