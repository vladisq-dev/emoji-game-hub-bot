from bot.keyboards.inline import get_arcade_kb, get_question_kb
from bot.utils.questions import INITIAL_QUESTIONS


def test_initial_90_questions_integrity() -> None:
    assert len(INITIAL_QUESTIONS) == 90

    for idx, q in enumerate(INITIAL_QUESTIONS):
        assert q["category"] in ("movies", "tech", "world"), f"Неверная категория в №{idx}"
        assert q["emoji"].strip() != "", f"Пустой эмодзи в №{idx}"
        assert len(q["options"]) == 4, f"Должно быть 4 варианта в №{idx}"
        assert q["answer"] in q["options"], f"Нет правильного ответа в вариантах №{idx}"


def test_keyboards_structure() -> None:
    kb = get_question_kb(["А", "Б", "В", "Г"])
    assert len(kb.inline_keyboard) == 5

    arcade_kb = get_arcade_kb()
    assert len(arcade_kb.inline_keyboard) == 3
