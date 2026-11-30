import asyncio
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.database.db import Database
from bot.keyboards.inline import get_arcade_kb

router = Router()

COMMAND_GAMES: dict[str, tuple[str, int]] = {
    "roll": ("🎲", 20),
    "dart": ("🎯", 20),
    "basket": ("🏀", 30),
    "slot": ("🎰", 50),
}

# значения слотов где выпали хотя бы два одинаковых символа или джекпот
SLOT_JACKPOTS = {1, 22, 43, 64}
SLOT_DOUBLE = {2, 3, 4, 5, 9, 13, 17, 21, 23, 24, 27, 32, 33, 38, 42, 44, 48, 52, 56, 60, 61, 62, 63}


def format_wait_time(seconds: int) -> str:
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    return f"{hours} ч {minutes} мин"


async def process_dice_round(
    target_msg: Message,
    user_id: int,
    full_name: str,
    emoji: str,
    bet: int,
    db: Database,
) -> None:
    stats = await db.get_user_stats(user_id)
    balance, _, _ = stats if stats else (50, 0, 0)

    if bet <= 0:
        await target_msg.answer("⚠️ Ставка должна быть больше нуля.")
        return

    if balance < bet:
        await target_msg.answer(
            f"❌ Не хватает очков для ставки <b>{bet}</b>!\n"
            f"Твой текущий банк: <b>{balance}</b> очков."
        )
        return

    await db.change_balance(user_id, -bet, full_name)
    dice_msg = await target_msg.answer_dice(emoji=emoji)
    val = dice_msg.dice.value

    await asyncio.sleep(3.0)

    multiplier = 0.0
    if emoji == "🎲" and val >= 4:
        multiplier = 2.0
    elif emoji == "🎯":
        if val == 6:
            multiplier = 3.0
        elif val == 5:
            multiplier = 2.0
    elif emoji == "🏀":
        if val == 5:
            multiplier = 2.5
        elif val == 4:
            multiplier = 2.0
    elif emoji == "🎰":
        if val in SLOT_JACKPOTS:
            multiplier = 4.0
        elif val in SLOT_DOUBLE:
            multiplier = 2.0

    if multiplier > 0:
        win_amount = int(bet * multiplier)
        new_balance = await db.change_balance(user_id, win_amount, full_name)
        result_text = f"🎉 <b>Победа! Выигрыш: +{win_amount} очков (x{multiplier:g})!</b>"
    else:
        new_balance = await db.change_balance(user_id, 0, full_name)
        result_text = f"💨 <b>Не повезло! Ставка {bet} очков сгорела.</b>"

    await target_msg.answer(
        f"{result_text}\n💎 Твой банк: <b>{new_balance}</b> очков",
        reply_markup=get_arcade_kb(),
    )


@router.callback_query(F.data == "claim_daily")
async def cb_claim_daily(callback: CallbackQuery, db: Database) -> None:
    success, value = await db.claim_daily(callback.from_user.id, callback.from_user.full_name, bonus=50)
    if success:
        await callback.answer(f"🎁 +50 очков! Твой банк: {value}", show_alert=True)
    else:
        await callback.answer(f"⏳ Бонус уже получен! Приходи через {format_wait_time(value)}.", show_alert=True)


@router.message(Command("daily"))
async def cmd_daily(message: Message, db: Database) -> None:
    success, value = await db.claim_daily(message.from_user.id, message.from_user.full_name, bonus=50)
    if success:
        await message.answer(f"🎁 <b>Ежедневный бонус +50 очков получен!</b>\n💎 Твой банк: <b>{value}</b> очков")
    else:
        await message.answer(f"⏳ Ты уже забирал бонус сегодня. Следующий будет доступен через <b>{format_wait_time(value)}</b>.")


@router.callback_query(F.data == "arcade_menu")
async def cb_arcade_menu(callback: CallbackQuery, db: Database) -> None:
    await callback.answer()
    stats = await db.get_user_stats(callback.from_user.id)
    balance, _, _ = stats if stats else (50, 0, 0)
    await callback.message.edit_text(
        f"🎰 <b>Эмодзи-Казино</b>\n\n"
        f"Твой банк: <b>{balance}</b> очков\n\n"
        f"<b>Правила выигрыша:</b>\n"
        f"• 🎲 Кубик (4, 5 или 6) → <b>x2</b> | <code>roll 100</code>\n"
        f"• 🎯 Дартс (5 → <b>x2</b>, центр 6 → <b>x3</b>) | <code>dart 100</code>\n"
        f"• 🏀 Баскет (4 → <b>x2</b>, чистый 5 → <b>x2.5</b>) | <code>basket 100</code>\n"
        f"• 🎰 Слоты (2 в ряд → <b>x2</b>, джекпот → <b>x4</b>) | <code>slot 100</code>",
        reply_markup=get_arcade_kb(),
    )


@router.callback_query(F.data.startswith("dice:"))
async def cb_play_dice(callback: CallbackQuery, db: Database) -> None:
    _, emoji, bet_str = callback.data.split(":")
    await callback.answer()
    await process_dice_round(
        target_msg=callback.message,
        user_id=callback.from_user.id,
        full_name=callback.from_user.full_name,
        emoji=emoji,
        bet=int(bet_str),
        db=db,
    )


@router.message(Command("roll", "dart", "basket", "slot"))
@router.message(F.text.lower().regexp(r"^(roll|dart|basket|slot)(\s+\d+)?$"))
async def cmd_quick_dice(message: Message, db: Database) -> None:
    if not message.text:
        return

    raw_cmd, *args = message.text.strip().split(maxsplit=1)
    clean_cmd, *_ = raw_cmd.lstrip("/").split("@")
    cmd_name = clean_cmd.lower()
    emoji, default_bet = COMMAND_GAMES[cmd_name]

    bet = default_bet
    if args:
        arg_str = next(iter(args)).strip()
        if not arg_str.isdigit():
            await message.answer(f"⚠️ Укажи ставку числом, например: <code>/{cmd_name} 100</code>")
            return
        bet = int(arg_str)

    await process_dice_round(
        target_msg=message,
        user_id=message.from_user.id,
        full_name=message.from_user.full_name,
        emoji=emoji,
        bet=bet,
        db=db,
    )
