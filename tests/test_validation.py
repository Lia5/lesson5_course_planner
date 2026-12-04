def test_load_lectures_from_stream():
    import io

    from app.data_loader import load_lectures

    text = "назва,тривалість_год,дз_год\nА,1.5,3\nБ,abc,3\n"
    lectures, warnings = load_lectures(io.StringIO(text))
    assert len(lectures) == 1
    assert len(warnings) == 1