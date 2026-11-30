from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.database.db import Database
from bot.keyboards.inline import (
    get_admin_categories_kb,
    get_admin_menu_kb,
    get_main_menu_kb,
)

router = Router()


class AddQuizState(StatesGroup):
    waiting_category = State()
    waiting_emoji = State()
    waiting_options = State()


async def safe_edit_text(callback: CallbackQuery, text: str, reply_markup=None) -> None:
    try:
        await callback.message.edit_text(text=text, reply_markup=reply_markup)
    except TelegramBadRequest:
        pass


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext, admin_id: int, db: Database) -> None:
    if message.from_user.id != admin_id:
        return

    await state.clear()
    questions = await db.get_questions_by_category("all")
    players = await db.get_top_players(limit=100)

    await message.answer(
        f"🛠 <b>Панель администратора</b>\n\n"
        f"🧩 Ребусов в базе: <b>{len(questions)}</b>\n"
        f"👥 Игроков в базе: <b>{len(players)}</b>\n\n"
        f"<b>Команды админа:</b>\n"
        f"• <code>/give ID сумма</code> — выдать очки игроку\n"
        f"• <code>/give сумма</code> (ответом на сообщение) — выдать очки в чате",
        reply_markup=get_admin_menu_kb(),
    )


@router.message(Command("give"))
async def cmd_give_coins(message: Message, admin_id: int, db: Database) -> None:
    if message.from_user.id != admin_id or not message.text:
        return

    _, *args = message.text.strip().split()
    target_id: int | None = None
    target_name = "Игрок"
    amount_str = ""

    # вариант 1: админ ответил на сообщение игрока (/give 500)
    if message.reply_to_message and message.reply_to_message.from_user and len(args) == 1:
        target_id = message.reply_to_message.from_user.id
        target_name = message.reply_to_message.from_user.full_name
        amount_str = next(iter(args))
    # вариант 2: админ указал ID и сумму (/give 123456789 500)
    elif len(args) == 2:
        id_str, amount_str = args
        if not id_str.isdigit():
            await message.answer("⚠️ ID игрока должен состоять из цифр.")
            return
        target_id = int(id_str)
    else:
        await message.answer(
            "⚠️ Неверный формат. Используй:\n"
            "• <code>/give 123456789 500</code>\n"
            "• или ответь на сообщение игрока: <code>/give 500</code>"
        )
        return

    try:
        amount = int(amount_str)
    except ValueError:
        await message.answer("⚠️ Сумма должна быть целым числом (например, <code>500</code> или <code>-100</code>).")
        return

    new_balance = await db.change_balance(target_id, amount, target_name)
    action = "начислено" if amount >= 0 else "списано"
    await message.answer(
        f"✅ Игроку <code>{target_id}</code> {action} <b>{abs(amount)}</b> очков.\n"
        f"💎 Новый банк игрока: <b>{new_balance}</b> очков."
    )


@router.callback_query(F.data == "admin_add_quiz")
async def cb_admin_start_add(callback: CallbackQuery, state: FSMContext, admin_id: int) -> None:
    if callback.from_user.id != admin_id:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await callback.answer()
    await state.set_state(AddQuizState.waiting_category)
    await safe_edit_text(
        callback,
        "➕ <b>Добавление нового ребуса</b>\n\nВыбери категорию:",
        reply_markup=get_admin_categories_kb(),
    )


@router.message(Command("add_quiz"))
async def cmd_add_quiz(message: Message, state: FSMContext, admin_id: int) -> None:
    if message.from_user.id != admin_id:
        return

    await state.set_state(AddQuizState.waiting_category)
    await message.answer(
        "➕ <b>Добавление нового ребуса</b>\n\nВыбери категорию:",
        reply_markup=get_admin_categories_kb(),
    )


@router.callback_query(F.data == "cancel_admin")
async def cb_cancel_admin(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    await safe_edit_text(callback, "❌ Действие отменено.", reply_markup=get_main_menu_kb())


@router.callback_query(AddQuizState.waiting_category, F.data.startswith("addcat:"))
async def cb_admin_category(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    _, category = callback.data.split(":", maxsplit=1)
    await state.update_data(new_category=category)
    await state.set_state(AddQuizState.waiting_emoji)
    await safe_edit_text(callback, "Отправь набор эмодзи для загадки (например: <code>🚀🌕👨‍🚀</code>):")


@router.message(AddQuizState.waiting_emoji)
async def msg_admin_emoji(message: Message, state: FSMContext) -> None:
    await state.update_data(new_emoji=message.text.strip())
    await state.set_state(AddQuizState.waiting_options)
    await message.answer(
        "Отправь <b>4 варианта ответа</b> через запятую.\n"
        "<i>Первым укажи правильный ответ</i> (при показе кнопки перемешаются):\n\n"
        "Пример: <code>Интерстеллар, Марсианин, Гравитация, Аполлон 13</code>"
    )


@router.message(AddQuizState.waiting_options)
async def msg_admin_options(message: Message, state: FSMContext, db: Database) -> None:
    options = [opt.strip() for opt in message.text.split(",") if opt.strip()]
    if len(options) != 4:
        await message.answer("⚠️ Нужно указать ровно 4 варианта через запятую. Попробуй ещё раз:")
        return

    data = await state.get_data()
    correct_answer = next(iter(options))

    await db.add_question(
        category=data["new_category"],
        emoji=data["new_emoji"],
        options=options,
        answer=correct_answer,
    )
    await state.clear()
    await message.answer(
        f"✅ <b>Ребус успешно добавлен в базу!</b>\n\n"
        f"Категория: <code>{data['new_category']}</code>\n"
        f"Загадка: {data['new_emoji']}\n"
        f"Правильный ответ: <b>{correct_answer}</b>",
        reply_markup=get_main_menu_kb(),
    )
