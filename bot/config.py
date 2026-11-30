import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Config:
    bot_token: str
    admin_id: int


def load_config() -> Config:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    admin_id_raw = os.getenv("ADMIN_ID")

    if not token:
        raise ValueError("Не найден BOT_TOKEN в .env")
    if not admin_id_raw or not admin_id_raw.isdigit():
        raise ValueError("Не указан или неверный ADMIN_ID в .env")

    return Config(bot_token=token, admin_id=int(admin_id_raw))
