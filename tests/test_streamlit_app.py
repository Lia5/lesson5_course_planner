import pytest
from streamlit.testing.v1 import AppTest
from app.config import APP_FILE

def open_page():
    return AppTest.from_file(APP_FILE, default_timeout=30).run()


def test_page_opens_without_errors():
    at = open_page()
    assert not at.exception
    assert not at.error
    assert len(at.metric) == 4


def test_no_lectures_selected_show_warning():
    at = open_page()
    at.sidebar.multiselect[0].set_value([]).run()
    assert not at.exception
    assert any("жодної лекції" in w.value for w in at.warning)


def test_missing_data_file_shows_error(monkeypatch):
    def fake_load(path):
        raise FileNotFoundError(2, "No such file", "data/lectures.csv")

    monkeypatch.setattr("app.data_loader.load_lectures", fake_load)
    at = open_page()
    assert not at.exception
    assert len(at.error) == 1
    assert "lectures.csv" in at.error[0].value


def test_schedule_with_zero_hours_does_not_crash(monkeypatch):
    zero = [{"name": "Нуль годин", "days": 3, "hours": 0.0}]
    monkeypatch.setattr("app.data_loader.load_schedules", lambda path: (zero, []))
    at = open_page()
    assert not at.exception
    df = at.dataframe[0].value
    row = df[df["Розклад"] == "Нуль годин"].iloc[0]
    assert row["Тривалість курсу"] == "—"


def test_lecture_table_total_matches_metric():
    at = open_page()
    table_sum = sum(float(x) for x in at.dataframe[1].value["Разом (год)"])
    assert table_sum == pytest.approx(float(at.metric[1].value))