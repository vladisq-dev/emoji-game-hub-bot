import random
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_main_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🧩 Классический Квиз", callback_data="choose_category"))
    builder.row(
        InlineKeyboardButton(text="⚡ Блиц (60 сек)", callback_data="start_blitz"),
        InlineKeyboardButton(text="🎰 Эмодзи-Казино", callback_data="arcade_menu"),
    )
    builder.row(InlineKeyboardButton(text="🎁 Бонус дня (+50)", callback_data="claim_daily"))
    builder.row(
        InlineKeyboardButton(text="🏆 ТОП-10 игроков", callback_data="leaderboard"),
        InlineKeyboardButton(text="📊 Моя статистика", callback_data="my_stats"),
    )
    return builder.as_markup()


def get_categories_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🎬 Кино и Аниме", callback_data="cat:movies"),
        InlineKeyboardButton(text="💻 IT и Игры", callback_data="cat:tech"),
    )
    builder.row(
        InlineKeyboardButton(text="🌍 Страны и Мир", callback_data="cat:world"),
        InlineKeyboardButton(text="🎲 Всё подряд", callback_data="cat:all"),
    )
    builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu"))
    return builder.as_markup()


def get_question_kb(options: list[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    shuffled = options.copy()
    random.shuffle(shuffled)

    for idx, option in enumerate(shuffled):
        builder.row(
            InlineKeyboardButton(
                text=option,
                callback_data=f"ans:{idx}:{option}",
            )
        )

    builder.row(InlineKeyboardButton(text="🏳️ Завершить игру", callback_data="stop_game"))
    return builder.as_markup()


def get_arcade_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🎲 Кубик (став. 20)", callback_data="dice:🎲:20"),
        InlineKeyboardButton(text="🎯 Дартс (став. 20)", callback_data="dice:🎯:20"),
    )
    builder.row(
        InlineKeyboardButton(text="🏀 Баскет (став. 30)", callback_data="dice:🏀:30"),
        InlineKeyboardButton(text="🎰 Слоты (став. 50)", callback_data="dice:🎰:50"),
    )
    builder.row(InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu"))
    return builder.as_markup()


def get_admin_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="➕ Добавить новый ребус", callback_data="admin_add_quiz"))
    builder.row(InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu"))
    return builder.as_markup()


def get_admin_categories_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🎬 Кино и Аниме", callback_data="addcat:movies"),
        InlineKeyboardButton(text="💻 IT и Игры", callback_data="addcat:tech"),
    )
    builder.row(InlineKeyboardButton(text="🌍 Страны и Мир", callback_data="addcat:world"))
    builder.row(InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_admin"))
    return builder.as_markup()


def get_back_to_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🧩 Играть снова", callback_data="choose_category"))
    builder.row(InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu"))
    return builder.as_markup()
