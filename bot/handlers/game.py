import random
import time
from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.database.db import Database
from bot.keyboards.inline import (
    get_back_to_menu_kb,
    get_categories_kb,
    get_main_menu_kb,
    get_question_kb,
)

router = Router()


class QuizState(StatesGroup):
    playing = State()
    blitz = State()


def format_lives(lives: int) -> str:
    return "❤️" * lives + "🖤" * (3 - lives)


async def safe_edit_text(callback: CallbackQuery, text: str, reply_markup=None) -> None:
    try:
        await callback.message.edit_text(text=text, reply_markup=reply_markup)
    except TelegramBadRequest:
        pass


async def send_next_question(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    data = await state.get_data()
    mode: str = data.get("mode", "classic")
    questions_pool: list[dict] = data.get("questions_pool", [])
    score: int = data.get("score", 0)
    lives: int = data.get("lives", 3)
    streak: int = data.get("streak", 0)
    end_time: float = data.get("end_time", 0.0)

    # проверка таймера для режима Блиц
    if mode == "blitz":
        time_left = int(end_time - time.monotonic())
        if time_left <= 0 or not questions_pool:
            await db.update_game_result(callback.from_user.id, score, callback.from_user.full_name)
            await state.clear()
            await safe_edit_text(
                callback,
                f"⏱ <b>Время вышло! Блиц завершён.</b>\n\n"
                f"⚡ Ты успел набрать: <b>{score}</b> очков!",
                reply_markup=get_back_to_menu_kb(),
            )
            return
    elif not questions_pool:
        await db.update_game_result(callback.from_user.id, score, callback.from_user.full_name)
        await state.clear()
        await safe_edit_text(
            callback,
            f"🎉 <b>Красава! Ты прошёл все ребусы!</b>\n\n"
            f"💎 Итоговый счёт: <b>{score}</b> очков\n"
            f"❤️ Осталось жизней: {format_lives(lives)}",
            reply_markup=get_back_to_menu_kb(),
        )
        return

    current_q = questions_pool.pop()
    await state.update_data(
        questions_pool=questions_pool,
        current_answer=current_q["answer"],
    )

    if mode == "blitz":
        time_left = max(1, int(end_time - time.monotonic()))
        header = f"⏱ Осталось: <b>{time_left} сек</b>  |  ⚡ Счёт: <b>{score}</b>"
    else:
        combo_badge = "  |  🔥 <b>Комбо x2!</b>" if streak >= 3 else ""
        header = f"Жизни: {format_lives(lives)}  |  Счёт: <b>{score}</b>{combo_badge}"

    text = f"{header}\n\nУгадай, что зашифровано:\n\n👉  <b>{current_q['emoji']}</b>"
    await safe_edit_text(callback, text, reply_markup=get_question_kb(current_q["options"]))


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    await db.register_user(
        user_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
    )
    await message.answer(
        f"Привет, <b>{message.from_user.first_name}</b>! 👋\n\n"
        f"Добро пожаловать в <b>Emoji Game Hub</b> (стартовый бонус: <b>50 очков</b>):\n"
        f"• 🧩 <b>Классический Квиз</b> — 90 ребусов, 3 жизни и Комбо x2 🔥\n"
        f"• ⚡ <b>Блиц (60 сек)</b> — максимум очков на скорость (+15 / -5)\n"
        f"• 🎰 <b>Эмодзи-Казино</b> — испытай удачу на свои очки!",
        reply_markup=get_main_menu_kb(),
    )


@router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    await safe_edit_text(callback, "🏠 <b>Главное меню</b>\n\nВыбери режим игры:", reply_markup=get_main_menu_kb())


@router.callback_query(F.data == "choose_category")
async def cb_choose_category(callback: CallbackQuery) -> None:
    await callback.answer()
    await safe_edit_text(callback, "🎯 <b>Выбери категорию ребусов:</b>", reply_markup=get_categories_kb())


@router.callback_query(F.data.startswith("cat:"))
async def cb_start_category(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    _, category = callback.data.split(":", maxsplit=1)
    questions = await db.get_questions_by_category(category)
    if not questions:
        await callback.answer("В этой категории пока нет вопросов!", show_alert=True)
        return

    await callback.answer()
    random.shuffle(questions)
    await state.set_state(QuizState.playing)
    await state.update_data(mode="classic", questions_pool=questions, score=0, lives=3, streak=0)
    await send_next_question(callback, state, db)


@router.callback_query(F.data == "start_blitz")
async def cb_start_blitz(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    questions = await db.get_questions_by_category("all")
    await callback.answer("⚡ Погнали! У тебя 60 секунд!")
    random.shuffle(questions)
    await state.set_state(QuizState.playing)
    await state.update_data(
        mode="blitz",
        questions_pool=questions,
        score=0,
        end_time=time.monotonic() + 60.0,
    )
    await send_next_question(callback, state, db)


@router.callback_query(QuizState.playing, F.data.startswith("ans:"))
async def cb_answer(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    _, _, selected_answer = callback.data.split(":", maxsplit=2)
    data = await state.get_data()
    mode: str = data.get("mode", "classic")
    correct_answer: str = data["current_answer"]
    score: int = data["score"]

    if mode == "blitz":
        if selected_answer == correct_answer:
            score += 15
            await callback.answer("⚡ +15 очков!")
        else:
            score = max(0, score - 5)
            await callback.answer(f"❌ -5! Было: {correct_answer}")
        await state.update_data(score=score)
        await send_next_question(callback, state, db)
        return

    lives: int = data["lives"]
    streak: int = data.get("streak", 0)

    if selected_answer == correct_answer:
        streak += 1
        points = 20 if streak >= 3 else 10
        score += points
        await state.update_data(score=score, streak=streak)
        msg = f"✅ Верно! +{points}" + (" (Комбо x2! 🔥)" if streak >= 3 else "")
        await callback.answer(msg)
        await send_next_question(callback, state, db)
    else:
        lives -= 1
        streak = 0
        if lives <= 0:
            await db.update_game_result(callback.from_user.id, score, callback.from_user.full_name)
            await state.clear()
            await callback.answer(f"❌ Неверно! Это было: {correct_answer}", show_alert=True)
            await safe_edit_text(
                callback,
                f"💀 <b>Игра окончена! Закончились жизни.</b>\n\n"
                f"Правильный ответ был: <b>{correct_answer}</b>\n"
                f"💎 Твой результат: <b>{score}</b> очков",
                reply_markup=get_back_to_menu_kb(),
            )
        else:
            await state.update_data(lives=lives, streak=streak)
            await callback.answer(f"❌ Ошибка! Правильный ответ: {correct_answer}", show_alert=True)
            await send_next_question(callback, state, db)


@router.callback_query(QuizState.playing, F.data == "stop_game")
async def cb_stop_game(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    await callback.answer()
    data = await state.get_data()
    score: int = data.get("score", 0)
    await db.update_game_result(callback.from_user.id, score, callback.from_user.full_name)
    await state.clear()
    await safe_edit_text(
        callback,
        f"🏳️ <b>Игра завершена.</b>\n\n💎 Набрано очков: <b>{score}</b>",
        reply_markup=get_back_to_menu_kb(),
    )


@router.callback_query(F.data == "leaderboard")
async def cb_leaderboard(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    top_players = await db.get_top_players(limit=10)
    if not top_players:
        text = "🏆 <b>ТОП-10 игроков</b>\n\nПока никого нет. Стань первым!"
    else:
        medals = ["🥇", "🥈", "🥉"]
        lines = ["🏆 <b>ТОП-10 игроков (по общему банку очков):</b>\n"]
        for idx, (full_name, best_score, total_score) in enumerate(top_players, start=1):
            prefix = medals[idx - 1] if idx <= 3 else f"<b>{idx}.</b>"
            lines.append(f"{prefix} {full_name} — банк: <b>{total_score}</b> (рекорд: {best_score})")
        text = "\n".join(lines)
    await safe_edit_text(callback, text, reply_markup=get_back_to_menu_kb())


@router.callback_query(F.data == "my_stats")
async def cb_my_stats(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    stats = await db.get_user_stats(callback.from_user.id)
    if not stats:
        text = "📊 Статистика пока пуста. Нажми «Классический Квиз»!"
    else:
        total_score, best_score, games_played = stats
        text = (
            f"📊 <b>Твоя статистика:</b>\n\n"
            f"💎 Текущий банк очков: <b>{total_score}</b>\n"
            f"🔥 Рекорд за одну игру: <b>{best_score}</b>\n"
            f"🎮 Сыграно партий: <b>{games_played}</b>"
        )
    await safe_edit_text(callback, text, reply_markup=get_back_to_menu_kb())
