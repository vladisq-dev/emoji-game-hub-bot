import pytest
from bot.database.db import Database


@pytest.mark.asyncio
async def test_questions_seeding_and_categories(tmp_path) -> None:
    db = Database(str(tmp_path / "test_hub.db"))
    await db.init_db()

    all_q = await db.get_questions_by_category("all")
    movies_q = await db.get_questions_by_category("movies")
    tech_q = await db.get_questions_by_category("tech")
    world_q = await db.get_questions_by_category("world")

    assert len(all_q) == 70
    assert len(movies_q) == 30
    assert len(tech_q) == 30
    assert len(world_q) == 30


@pytest.mark.asyncio
async def test_add_question_via_admin(tmp_path) -> None:
    db = Database(str(tmp_path / "test_hub.db"))
    await db.init_db()

    await db.add_question(
        category="tech",
        emoji="🚀🐍✨",
        options=["FastAPI", "Django", "Flask", "Aiogram"],
        answer="FastAPI",
    )

    tech_q = await db.get_questions_by_category("tech")
    assert len(tech_q) == 31


@pytest.mark.asyncio
async def test_arcade_balance_and_stats(tmp_path) -> None:
    db = Database(str(tmp_path / "test_hub.db"))
    await db.init_db()

    await db.register_user(101, "vlad_dev", "Vladislav")
    # стартовый банк 50 + выигрыш 40 = 90
    bal = await db.change_balance(101, 40, "Vladislav")
    assert bal == 90

    # списываем больше чем есть — баланс должен упереться в 0, а не уйти в минус
    bal_after_loss = await db.change_balance(101, -500, "Vladislav")
    assert bal_after_loss == 0
