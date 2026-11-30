import json
import time
import aiosqlite
from bot.utils.questions import INITIAL_QUESTIONS


class Database:
    def __init__(self, db_path: str = "quiz_game.db") -> None:
        self.db_path = db_path

    async def init_db(self) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA journal_mode=WAL;")
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    total_score INTEGER DEFAULT 50,
                    best_score INTEGER DEFAULT 0,
                    games_played INTEGER DEFAULT 0,
                    last_daily INTEGER DEFAULT 0
                )
                """
            )
            # если таблица уже была создана раньше без колонки last_daily — аккуратно добавляем её
            try:
                await db.execute("ALTER TABLE users ADD COLUMN last_daily INTEGER DEFAULT 0;")
            except aiosqlite.OperationalError:
                pass

            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    emoji TEXT NOT NULL,
                    options_json TEXT NOT NULL,
                    answer TEXT NOT NULL
                )
                """
            )
            await db.execute("CREATE INDEX IF NOT EXISTS idx_questions_category ON questions(category);")

            async with db.execute("SELECT COUNT(*) FROM questions") as cursor:
                (count,) = await cursor.fetchone()
                if count == 0:
                    await db.executemany(
                        """
                        INSERT INTO questions (category, emoji, options_json, answer)
                        VALUES (?, ?, ?, ?)
                        """,
                        [
                            (q["category"], q["emoji"], json.dumps(q["options"], ensure_ascii=False), q["answer"])
                            for q in INITIAL_QUESTIONS
                        ],
                    )
            await db.commit()

    async def register_user(self, user_id: int, username: str | None, full_name: str) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, username, full_name, total_score)
                VALUES (?, ?, ?, 50)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    full_name = excluded.full_name
                """,
                (user_id, username, full_name),
            )
            await db.commit()

    async def update_game_result(self, user_id: int, round_score: int, full_name: str = "Игрок") -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, full_name, total_score, best_score, games_played)
                VALUES (?, ?, 50 + ?, ?, 1)
                ON CONFLICT(user_id) DO UPDATE SET
                    total_score = MAX(0, users.total_score + ?),
                    best_score = MAX(users.best_score, ?),
                    games_played = users.games_played + 1
                """,
                (user_id, full_name, round_score, max(0, round_score), round_score, max(0, round_score)),
            )
            await db.commit()

    async def change_balance(self, user_id: int, delta: int, full_name: str = "Игрок") -> int:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, full_name, total_score)
                VALUES (?, ?, MAX(0, 50 + ?))
                ON CONFLICT(user_id) DO UPDATE SET
                    total_score = MAX(0, users.total_score + ?)
                """,
                (user_id, full_name, delta, delta),
            )
            await db.commit()
            async with db.execute("SELECT total_score FROM users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                if not row:
                    return 0
                (balance,) = row
                return balance

    async def claim_daily(self, user_id: int, full_name: str = "Игрок", bonus: int = 50) -> tuple[bool, int]:
        """Возвращает (успех, новый_баланс_или_остаток_секунд_до_следующего)."""
        now = int(time.time())
        cooldown = 86400  # 24 часа

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO users (user_id, full_name, total_score, last_daily)
                VALUES (?, ?, 50, 0)
                ON CONFLICT(user_id) DO NOTHING
                """,
                (user_id, full_name),
            )
            async with db.execute("SELECT total_score, last_daily FROM users WHERE user_id = ?", (user_id,)) as cursor:
                row = await cursor.fetchone()
                total_score, last_daily = row if row else (50, 0)

            elapsed = now - last_daily
            if elapsed < cooldown:
                return False, cooldown - elapsed

            new_balance = total_score + bonus
            await db.execute(
                "UPDATE users SET total_score = ?, last_daily = ? WHERE user_id = ?",
                (new_balance, now, user_id),
            )
            await db.commit()
            return True, new_balance

    async def get_top_players(self, limit: int = 10) -> list[tuple]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT full_name, best_score, total_score
                FROM users
                ORDER BY total_score DESC, best_score DESC
                LIMIT ?
                """,
                (limit,),
            ) as cursor:
                return await cursor.fetchall()

    async def get_user_stats(self, user_id: int) -> tuple | None:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                """
                SELECT total_score, best_score, games_played
                FROM users
                WHERE user_id = ?
                """,
                (user_id,),
            ) as cursor:
                return await cursor.fetchone()

    async def get_questions_by_category(self, category: str) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as db:
            if category == "all":
                query = "SELECT id, category, emoji, options_json, answer FROM questions"
                params = ()
            else:
                query = "SELECT id, category, emoji, options_json, answer FROM questions WHERE category = ?"
                params = (category,)

            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [
                    {
                        "id": q_id,
                        "category": cat,
                        "emoji": emoji,
                        "options": json.loads(opts_json),
                        "answer": ans,
                    }
                    for q_id, cat, emoji, opts_json, ans in rows
                ]

    async def add_question(self, category: str, emoji: str, options: list[str], answer: str) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO questions (category, emoji, options_json, answer)
                VALUES (?, ?, ?, ?)
                """,
                (category, emoji, json.dumps(options, ensure_ascii=False), answer),
            )
            await db.commit()
