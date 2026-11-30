from typing import TypedDict


class Question(TypedDict):
    category: str
    emoji: str
    options: list[str]
    answer: str


INITIAL_QUESTIONS: list[Question] = [
    # --- КАТЕГОРИЯ: movies (Кино, Сериалы и Аниме — 30 шт.) ---
    {"category": "movies", "emoji": "🧙‍♂️⚡👓", "options": ["Властелин колец", "Гарри Поттер", "Ведьмак", "Доктор Стрэндж"], "answer": "Гарри Поттер"},
    {"category": "movies", "emoji": "🗡️🌑⬆️", "options": ["Наруто", "Поднятие уровня в одиночку", "Блич", "Атака титанов"], "answer": "Поднятие уровня в одиночку"},
    {"category": "movies", "emoji": "🚢🧊💔", "options": ["Пираты Карибского моря", "Титаник", "Интерстеллар", "Аватар"], "answer": "Титаник"},
    {"category": "movies", "emoji": "🧪💊🕵️", "options": ["Монолог фармацевта", "Тетрадь смерти", "Шерлок", "Во все тяжкие"], "answer": "Монолог фармацевта"},
    {"category": "movies", "emoji": "🦇🃏🌃", "options": ["Человек-паук", "Бэтмен", "Железный человек", "Дэдпул"], "answer": "Бэтмен"},
    {"category": "movies", "emoji": "🐺📈💵", "options": ["Волк с Уолл-стрит", "Бойцовский клуб", "Джентльмены", "Оппенгеймер"], "answer": "Волк с Уолл-стрит"},
    {"category": "movies", "emoji": "🕶️💊🐇", "options": ["Матрица", "Начало", "Бегущий по лезвию", "Терминатор"], "answer": "Матрица"},
    {"category": "movies", "emoji": "📓🍎✍️", "options": ["Тетрадь смерти", "Код Гиас", "Токийский гуль", "Человек-бензопила"], "answer": "Тетрадь смерти"},
    {"category": "movies", "emoji": "💍🌋🧝", "options": ["Игра престолов", "Хроники Нарнии", "Властелин колец", "Хоббит"], "answer": "Властелин колец"},
    {"category": "movies", "emoji": "🕷️🕸️🏙️", "options": ["Веном", "Человек-паук", "Сорвиголова", "Флэш"], "answer": "Человек-паук"},
    {"category": "movies", "emoji": "🏴‍☠️🧭🌊", "options": ["Ван-Пис", "Пираты Карибского моря", "Остров сокровищ", "Водный мир"], "answer": "Пираты Карибского моря"},
    {"category": "movies", "emoji": "🦁👑🌅", "options": ["Мадагаскар", "Король Лев", "Книга джунглей", "Зверополис"], "answer": "Король Лев"},
    {"category": "movies", "emoji": "🚀🕳️⏳", "options": ["Марсианин", "Гравитация", "Интерстеллар", "Дюна"], "answer": "Интерстеллар"},
    {"category": "movies", "emoji": "🧸🍺🤬", "options": ["Третий лишний", "Паддингтон", "Винни-Пух", "Кунг-фу Панда"], "answer": "Третий лишний"},
    {"category": "movies", "emoji": "🍜🍥🦊", "options": ["Блич", "Наруто", "Магическая битва", "Клинок, рассекающий демонов"], "answer": "Наруто"},
    {"category": "movies", "emoji": "🧱🏰👹", "options": ["Берсерк", "Атака титанов", "Сага о Винланде", "Ванпанчмен"], "answer": "Атака титанов"},
    {"category": "movies", "emoji": "👨‍🔬🚐💎", "options": ["Озарк", "Во все тяжкие", "Лучше звоните Солу", "Нарко"], "answer": "Во все тяжкие"},
    {"category": "movies", "emoji": "🏜️🐛👑", "options": ["Безумный Макс", "Звёздные войны", "Дюна", "Аладдин"], "answer": "Дюна"},
    {"category": "movies", "emoji": "🥊👊🧼", "options": ["Рокки", "Бойцовский клуб", "Крид", "Бешеный бык"], "answer": "Бойцовский клуб"},
    {"category": "movies", "emoji": "🤖🦾🕶️", "options": ["Робокоп", "Терминатор", "Трансформеры", "Киберпанк"], "answer": "Терминатор"},
    {"category": "movies", "emoji": "🧛‍♂️🏰🩸", "options": ["Сумерки", "Дракула", "Ван Хельсинг", "Интервью с вампиром"], "answer": "Дракула"},
    {"category": "movies", "emoji": "🎈🤡🌧️", "options": ["Джокер", "Оно", "Пила", "Заклятие"], "answer": "Оно"},
    {"category": "movies", "emoji": "❄️👸⛄", "options": ["Храбрая сердцем", "Холодное сердце", "Рапунцель", "Моана"], "answer": "Холодное сердце"},
    {"category": "movies", "emoji": "🦖🌴🚙", "options": ["Кинг-Конг", "Парк Юрского периода", "Годзилла", "Аватар"], "answer": "Парк Юрского периода"},
    {"category": "movies", "emoji": "👻🚫🔫", "options": ["Люди в чёрном", "Охотники за привидениями", "Сверхъестественное", "Битлджус"], "answer": "Охотники за привидениями"},
    {"category": "movies", "emoji": "🎻🕵️‍♂️🔍", "options": ["Пуаро", "Шерлок", "Люпен", "Достать ножи"], "answer": "Шерлок"},
    {"category": "movies", "emoji": "👹⚔️🎋", "options": ["Блич", "Клинок, рассекающий демонов", "Магическая битва", "Инуяся"], "answer": "Клинок, рассекающий демонов"},
    {"category": "movies", "emoji": "🏴‍☠️👒🍖", "options": ["Хвост Феи", "Ван-Пис", "Семь смертных грехов", "Чёрный клевер"], "answer": "Ван-Пис"},
    {"category": "movies", "emoji": "🛸👽🚲", "options": ["Прибытие", "Инопланетянин", "Очень странные дела", "Знаки"], "answer": "Инопланетянин"},
    {"category": "movies", "emoji": "🏎️💨👨‍🦲", "options": ["Такси", "Форсаж", "Драйв", "Ford против Ferrari"], "answer": "Форсаж"},

    # --- КАТЕГОРИЯ: tech (IT, Программирование и Игры — 30 шт.) ---
    {"category": "tech", "emoji": "🐍💻🤖", "options": ["C++", "JavaScript", "Python", "Java"], "answer": "Python"},
    {"category": "tech", "emoji": "🟩⛏️💎", "options": ["Terraria", "Roblox", "Minecraft", "Albion Online"], "answer": "Minecraft"},
    {"category": "tech", "emoji": "🐙🐱🌿", "options": ["GitLab", "GitHub", "Bitbucket", "Docker"], "answer": "GitHub"},
    {"category": "tech", "emoji": "🐳📦🚢", "options": ["Kubernetes", "Docker", "Linux", "Nginx"], "answer": "Docker"},
    {"category": "tech", "emoji": "🐧💻🔓", "options": ["Windows", "macOS", "Linux", "Android"], "answer": "Linux"},
    {"category": "tech", "emoji": "✈️📨🤖", "options": ["WhatsApp", "Discord", "Telegram", "VK"], "answer": "Telegram"},
    {"category": "tech", "emoji": "🔫💣🗺️", "options": ["Valorant", "Counter-Strike", "PUBG", "Apex Legends"], "answer": "Counter-Strike"},
    {"category": "tech", "emoji": "🚗⚽🚀", "options": ["Need for Speed", "Rocket League", "Forza Horizon", "FIFA"], "answer": "Rocket League"},
    {"category": "tech", "emoji": "🗡️🐎🐺", "options": ["Skyrim", "Ведьмак 3", "Dark Souls", "Elden Ring"], "answer": "Ведьмак 3"},
    {"category": "tech", "emoji": "🧱🎮👦", "options": ["Minecraft", "Lego Worlds", "Roblox", "Fortnite"], "answer": "Roblox"},
    {"category": "tech", "emoji": "🗄️🔍📊", "options": ["HTML", "CSS", "SQL", "Bash"], "answer": "SQL"},
    {"category": "tech", "emoji": "☕💻🏢", "options": ["Python", "Java", "Rust", "Go"], "answer": "Java"},
    {"category": "tech", "emoji": "👾🕹️🚀", "options": ["Tetris", "Pac-Man", "Space Invaders", "Mario"], "answer": "Space Invaders"},
    {"category": "tech", "emoji": "🪂🏝️🍳", "options": ["Fortnite", "PUBG", "Warzone", "Rust"], "answer": "PUBG"},
    {"category": "tech", "emoji": "🦊🌐🔒", "options": ["Google Chrome", "Mozilla Firefox", "Opera", "Safari"], "answer": "Mozilla Firefox"},
    {"category": "tech", "emoji": "🦀⚡🔒", "options": ["C++", "Rust", "Go", "Swift"], "answer": "Rust"},
    {"category": "tech", "emoji": "🐹🚀☁️", "options": ["Python", "Go", "Kotlin", "Ruby"], "answer": "Go"},
    {"category": "tech", "emoji": "🍎📱💻", "options": ["Samsung", "Apple", "Xiaomi", "Huawei"], "answer": "Apple"},
    {"category": "tech", "emoji": "🎮🎧💬", "options": ["TeamSpeak", "Discord", "Skype", "Zoom"], "answer": "Discord"},
    {"category": "tech", "emoji": "🚂🎮💸", "options": ["Epic Games", "Steam", "GOG", "Origin"], "answer": "Steam"},
    {"category": "tech", "emoji": "🤠🐎🌅", "options": ["GTA V", "Red Dead Redemption 2", "Cyberpunk 2077", "Mafia"], "answer": "Red Dead Redemption 2"},
    {"category": "tech", "emoji": "🌆🦾🚗", "options": ["Watch Dogs", "Cyberpunk 2077", "Deus Ex", "Detroit"], "answer": "Cyberpunk 2077"},
    {"category": "tech", "emoji": "🍄🐢👸", "options": ["Sonic", "Super Mario", "Crash Bandicoot", "Zelda"], "answer": "Super Mario"},
    {"category": "tech", "emoji": "🟡👻🍒", "options": ["Tetris", "Pac-Man", "Snake", "Bomberman"], "answer": "Pac-Man"},
    {"category": "tech", "emoji": "🚀🔪👨‍🚀", "options": ["Lethal Company", "Among Us", "Fall Guys", "Subnautica"], "answer": "Among Us"},
    {"category": "tech", "emoji": "🐉🗣️🏔️", "options": ["Dark Souls", "Skyrim", "Dragon Age", "Oblivion"], "answer": "Skyrim"},
    {"category": "tech", "emoji": "⚔️🛡️🏰", "options": ["Dota 2", "League of Legends", "Warcraft III", "Albion Online"], "answer": "Warcraft III"},
    {"category": "tech", "emoji": "☢️🎒🔫", "options": ["Metro 2033", "S.T.A.L.K.E.R.", "Fallout", "DayZ"], "answer": "S.T.A.L.K.E.R."},
    {"category": "tech", "emoji": "🧪🔬🟠", "options": ["Half-Life", "Portal", "BioShock", "Control"], "answer": "Portal"},
    {"category": "tech", "emoji": "🌐🎨📐", "options": ["Python", "HTML & CSS", "SQL", "C#"], "answer": "HTML & CSS"},

    # --- КАТЕГОРИЯ: world (Страны, Города и Мир — 30 шт.) ---
    {"category": "world", "emoji": "🇨🇳🐉🧱", "options": ["Япония", "Южная Корея", "Китай", "Вьетнам"], "answer": "Китай"},
    {"category": "world", "emoji": "🗼🥐🎨", "options": ["Италия", "Испания", "Франция", "Бельгия"], "answer": "Франция"},
    {"category": "world", "emoji": "🍕🍝🏛️", "options": ["Греция", "Италия", "Турция", "Португалия"], "answer": "Италия"},
    {"category": "world", "emoji": "🍣🗾🌸", "options": ["Китай", "Таиланд", "Япония", "Южная Корея"], "answer": "Япония"},
    {"category": "world", "emoji": "🐪🏜️🔺", "options": ["Марокко", "ОАЭ", "Египет", "Иордания"], "answer": "Египет"},
    {"category": "world", "emoji": "🐻❄️🪆", "options": ["Канада", "Россия", "Финляндия", "Норвегия"], "answer": "Россия"},
    {"category": "world", "emoji": "🦘🪃🐨", "options": ["Новая Зеландия", "ЮАР", "Австралия", "Бразилия"], "answer": "Австралия"},
    {"category": "world", "emoji": "🗽🍔🦅", "options": ["Великобритания", "Канада", "США", "Австралия"], "answer": "США"},
    {"category": "world", "emoji": "⚽🌴☕", "options": ["Аргентина", "Бразилия", "Колумбия", "Мексика"], "answer": "Бразилия"},
    {"category": "world", "emoji": "🍁🏒🦌", "options": ["Швеция", "Канада", "Финляндия", "Швейцария"], "answer": "Канада"},
]