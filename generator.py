"""
generator.py — генератор CSV для схемы startgame
Выход: ./data/
Опции (по желанию):
  ./data/input/games_seed.csv  (cols: title,series)
  ./data/input/studios_seed.csv (col: name)
"""
import random
import hashlib
import uuid
import json
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

# ----------------------------
# Параметры
# ----------------------------
OUT_DIR = Path("./data")
IN_DIR = Path("./data/input")
OUT_DIR.mkdir(parents=True, exist_ok=True)
IN_DIR.mkdir(parents=True, exist_ok=True)

USERS_COUNT = 800
AUTHORS_COUNT = 70
GAMES_COUNT = 600
ARTICLES_COUNT = 700
VIDEOS_COUNT = 500
REVIEWS_COUNT = 7000
COMMENTS_COUNT = 12000
SUBSCRIPTIONS_COUNT = 6000
GENRES_COUNT = 12
PLATFORMS_COUNT = 10
AUDIT_ENTRIES = 2000

START_DATE = datetime(2018, 1, 1)
END_DATE = datetime(2025, 1, 1)

def rand_date():
    delta = END_DATE - START_DATE
    return START_DATE + timedelta(seconds=random.randint(0, int((END_DATE-START_DATE).total_seconds())))

def iso(dt):
    if dt is None:
        return None
    if isinstance(dt, datetime):
        return dt.isoformat()
    return str(dt)

def write_csv(filename, fieldnames, rows):
    df = pd.DataFrame(rows, columns=fieldnames)
    df.to_csv(OUT_DIR / filename, index=False)
    return df

# ----------------------------
# Username / email / password helpers
# ----------------------------
first_parts = [
    "neo","red","iron","crimson","shadow","lucky","pixel","storm","void","alpha","omega",
    "silent","raven","ember","frost","nova","vortex","drift","arc","sage","blade","ghost"
]
second_parts = [
    "player","gamer","hunter","runner","x","master","pro","noob","ninja","mage","relic",
    "quest","strike","shift","pulse","craft","forge","drake","wolf","bear","fox"
]
email_domains = ["example.com", "mail.com", "gamerhub.com", "playmail.com"]

used_usernames = set()
used_emails = set()

def make_username():
    base = random.choice(first_parts) + random.choice(second_parts)
    if random.random() < 0.25:
        base += str(random.randint(1,99))
    uname = base
    suffix = 1
    while uname in used_usernames:
        suffix += 1
        uname = f"{base}{suffix}"
    used_usernames.add(uname)
    return uname

def make_email(username):
    domain = random.choice(email_domains)
    email = f"{username}@{domain}"
    suffix = 1
    while email in used_emails:
        suffix += 1
        email = f"{username}{suffix}@{domain}"
    used_emails.add(email)
    return email

import bcrypt
import uuid

def make_password_hash(username: str) -> str:
    raw_password = f"{username}_secret123"
    hashed = bcrypt.hashpw(raw_password.encode('utf-8'), bcrypt.gensalt(rounds=12))    
    return hashed.decode('utf-8')

# ----------------------------
# Load / generate studios (developers)
# ----------------------------
studios_seed = IN_DIR / "studios_seed.csv"
studios = []
if studios_seed.exists():
    try:
        df = pd.read_csv(studios_seed)
        seeds = [str(x).strip() for x in df.get('name', []).tolist() if str(x).strip()]
        studios = list(dict.fromkeys(seeds))
    except Exception:
        studios = []

if not studios:
    prefixes = ["Studio", "Games", "Interactive", "Works", "Team", "Labs", "Entertainment", "Soft"]
    adjs = ["Blue","Red","Silver","Black","Golden","Indie","Bright","Midnight","Pixel","Iron","Nebula","Crimson","Void","Arc"]
    nouns = ["Forge","Edge","Pixel","Echo","Axis","Motion","Bound","Pulse","Haven","Orbit","Byte","Crest","Foundry","Beacon"]
    sset = set()
    attempts = 0
    while len(studios) < 120 and attempts < 2000:
        attempts += 1
        if random.random() < 0.6:
            name = f"{random.choice(adjs)} {random.choice(nouns)} {random.choice(prefixes)}"
        else:
            name = f"{random.choice(prefixes)} {random.choice(adjs)}"
        if name not in sset:
            sset.add(name)
            studios.append(name)
    if len(studios) < 50:
        studios = [f"Studio {i}" for i in range(1,121)]

# ----------------------------
# Load / generate game titles + series
# ----------------------------
seed_games_path = IN_DIR / "games_seed.csv"
games_pairs = []
if seed_games_path.exists():
    df = pd.read_csv(seed_games_path)
    titles = df.get('title').tolist()
    series_list = df.get('series').tolist() if 'series' in df.columns else [None]*len(titles)
    for i in range(GAMES_COUNT):
        idx = i % len(titles)
        games_pairs.append((titles[idx], series_list[idx] if idx < len(series_list) else None))
else:
    adjectives = [
        "Iron","Crimson","Shadow","Eternal","Silent","Forsaken","Broken","Dark","Neon","Vengeful",
        "Atomic","Midnight","Golden","Lost","Savage","Frozen","Star","Rogue","Mythic","Phantom",
        "Obsidian","Scarlet","Wild","Grim","Radiant","Stellar","Spectral","Thunder","Ancient","Infinite, Final"
    ]
    nouns = [
        "Horizon","Dawn","Frontier","Legacy","Odyssey","Reckoning","Remnant","Chronicles","Saga","Warfare",
        "Sanctum","Kingdom","Expanse","Protocol","Project","Echoes","Descent","Runes","Harbor","Citadel",
        "Vanguard","Strike","Rebellion","Nemesis","Quest","Tide","Dominion","Labyrinth","Rift","Throne"
    ]
    series_prefix = ["Chronicles of", "Legends of", "Tales of", "Saga of", "Adventures of", "Secrets of"]
    series_nouns = ["Aether","Elders","Dusk","Eden","Valiance","Aurora","Void","Gaia","Nyx","Orion","Arcana","Eclipse","Warden"]
    series_pool = [f"{pref} {s}" for pref in series_prefix for s in series_nouns[:8]]
    random.shuffle(series_pool)
    titles_set = set()
    attempts = 0
    while len(games_pairs) < GAMES_COUNT and attempts < 10000:
        attempts += 1
        adj = random.choice(adjectives)
        noun = random.choice(nouns)
        if random.random() < 0.15:
            extra = random.choice(nouns)
            title = f"{adj} {noun}: {extra}"
        else:
            title = f"{adj} {noun}"
        title = title.replace("  ", " ").strip()
        if title in titles_set:
            continue
        titles_set.add(title)
        series = random.choice(series_pool) if random.random() < 0.25 else None
        games_pairs.append((title, series))

# ----------------------------
# Genres & Platforms (match DDL)
# ----------------------------
default_genres = ["Action","RPG", "JRPG", "Adventure","Strategy","Horror","Platformer","Puzzle","Simulation","Sports","Racing","Stealth","Survival"]
genres = []
for i, name in enumerate(default_genres[:max(GENRES_COUNT,1)], start=1):
    genres.append({"id": i, "name": name, "description": f"Жанр {name}"})
write_csv("genres.csv", ["id","name","description"], genres)

platforms_data = [
    {"name": "PC", "manufacturer": "Various", "release_year": 1975, "description": "Персональный компьютер"},
    {"name": "PlayStation 5", "manufacturer": "Sony", "release_year": 2020, "description": "Домашняя консоль нового поколения"},
    {"name": "Xbox Series X", "manufacturer": "Microsoft", "release_year": 2020, "description": "Домашняя консоль нового поколения"},
    {"name": "Nintendo Switch", "manufacturer": "Nintendo", "release_year": 2017, "description": "Гибридная портативная и домашняя консоль"},
    {"name": "Mobile", "manufacturer": "Various", "release_year": 2007, "description": "Смартфоны и планшеты"},
    {"name": "Linux", "manufacturer": "Community", "release_year": 1991, "description": "Операционная система с открытым исходным кодом"},
    {"name": "Mac", "manufacturer": "Apple", "release_year": 1984, "description": "Персональный компьютер Apple"},
    {"name": "Stadia", "manufacturer": "Google", "release_year": 2019, "description": "Облачная игровая платформа"},
    {"name": "PlayStation 4", "manufacturer": "Sony", "release_year": 2013, "description": "Домашняя консоль предыдущего поколения"},
    {"name": "Xbox One", "manufacturer": "Microsoft", "release_year": 2013, "description": "Домашняя консоль предыдущего поколения"}
]

platforms = []
for i, p in enumerate(platforms_data[:PLATFORMS_COUNT], start=1):
    platforms.append({
        "id": i,
        "name": p["name"],
        "manufacturer": p["manufacturer"],
        "release_year": p["release_year"],
        "description": p["description"]
    })

write_csv("platforms.csv", ["id","name","manufacturer","release_year","description"], platforms)

# ----------------------------
# USERS
# ----------------------------
users = []
for i in range(1, USERS_COUNT + 1):
    username = make_username()
    email = make_email(username)
    users.append({
        "id": i,
        "username": username,
        "email": email,
        "password_hash": make_password_hash(username),
        "role": random.choices(["user","admin","moderator"], weights=[0.9,0.05,0.05])[0],
        "created_at": iso(rand_date()),
        "is_blocked": random.random() < 0.03
    })
write_csv("users.csv", ["id","username","email","password_hash","role","created_at","is_blocked"], users)

# ----------------------------
# AUTHORS (1:1 with some users)
# ----------------------------
author_users = random.sample(users, AUTHORS_COUNT)
authors = []
for idx, u in enumerate(author_users, start=1):
    authors.append({
        "id": idx,
        "user_id": u["id"],
        "bio": "Автор портала StartGame. Пишу обзоры и аналитические материалы.",
        "followers_count": random.randint(20, 12000),
        "status": random.choice(["active","former"]),
        "created_at": iso(rand_date())
    })
write_csv("authors.csv", ["id","user_id","bio","followers_count","status","created_at"], authors)

# ----------------------------
# SUBSCRIPTIONS (user -> author) UNIQUE(user_id,author_id)
# ----------------------------
subs_set = set()
subscriptions = []
while len(subscriptions) < SUBSCRIPTIONS_COUNT:
    u = random.choice(users)
    a = random.choice(authors)
    key = (u["id"], a["id"])
    if key in subs_set:
        continue
    subs_set.add(key)
    subscriptions.append({"id": len(subscriptions)+1, "user_id": u["id"], "author_id": a["id"], "created_at": iso(rand_date())})
write_csv("subscriptions.csv", ["id","user_id","author_id","created_at"], subscriptions)

# ----------------------------
# GAMES
# ----------------------------
game_description_templates = [
    "{title} — видеоигра разработанная студией {dev}.",
    "{title} — проект студии {dev} ориентированный на игровое погружение.",
    "{title} — игра в которой особое внимание уделено атмосфере и подаче.",
    "{title} — интерактивный проект с акцентом на игровой опыт.",
    "{title} — авторская работа студии {dev} для широкой аудитории.",
    "{title} — современная видеоигра с продуманной структурой и механиками.",
    "{title} — проект созданный студией {dev} с упором на вовлеченность игрока."
]

games_rows = []
for idx, (title, series) in enumerate(games_pairs, start=1):
    dev = random.choice(studios)
    desc_template = random.choice(game_description_templates)
    description = desc_template.format(title=title, dev=dev)

    games_rows.append({
        "id": idx,
        "title": title,
        "description": description,
        "release_date": rand_date().date().isoformat(),
        "developer": dev
    })

write_csv(
    "games.csv",
    ["id","title","description","release_date","developer"],
    games_rows
)

# ----------------------------
# game_genres (N:M) — link games to 1-3 genres each (no extra fields)
# ----------------------------
game_genres = []
gid = 1
for game in games_rows:
    chosen = random.sample(genres, k=random.randint(1, min(3, len(genres))))
    for prio, g in enumerate(chosen):
        game_genres.append({"id": gid, "game_id": game["id"], "genre_id": g["id"], "priority": prio})
        gid += 1
write_csv("game_genres.csv", ["id","game_id","genre_id","priority"], game_genres)

# ----------------------------
# game_platforms (N:M) — link games to platforms (no extra fields beyond schema)
# ----------------------------
game_platforms = []
gp_id = 1
for game in games_rows:
    chosen = random.sample(platforms, k=random.randint(1, min(4, len(platforms))))
    for p in chosen:
        game_platforms.append({
            "id": gp_id,
            "game_id": game["id"],
            "platform_id": p["id"],
            "release_date": game["release_date"],
            "region": random.choice(["Global","NA","EU","JP","RU"])
        })
        gp_id += 1
write_csv("game_platforms.csv", ["id","game_id","platform_id","release_date","region"], game_platforms)

content_items = []
content_item_id = 1

# ----------------------------
# VIDEOS
# ----------------------------
video_title_templates = [
    "Видеоразбор | {game}",
    "Трейлер и первые впечатления | {game}",
    "История серии {series}",
    "Геймплей и механики | {game}",
    "Первые часы в {game}",
    "Стоит ли играть в {game}?",
    "Секреты и пасхалки в {game}",
    "Почему {game} работает (или нет)",
    "Что важно знать перед стартом | {game}",
    "Ошибки новичков в {game}",
    "Сильные и слабые стороны {game}",
    "Лучшие моменты {game}",
    "Разработчики и идеи {game}",
    "Почему {game} вызвал столько споров",
    "Глубокий разбор {game}",
    "Что {game} делает иначе",
    "Чем {game} отличается от конкурентов",
    "Разбор ключевых решений в {game}"
]

videos = []
for i in range(1, VIDEOS_COUNT + 1):
    a = random.choice(authors)
    g = random.choice(games_rows)
    template = random.choice(video_title_templates)
    # если {series} есть в шаблоне, а у игры серии нет, заменяем на обычный шаблон
    if "{series}" in template and not g.get("series"):
        template = "Видеоразбор | {game}"
    title = template.format(game=g["title"], series=g.get("series",""))
    published_at = iso(rand_date())

    ci_id = content_item_id
    content_items.append({
        "id": ci_id,
        "type": "video",
        "author_id": a["id"],
        "created_at": published_at
    })
    content_item_id += 1
    
    videos.append({
        "id": i,
        "content_item_id": ci_id,
        "title": title,
        "url": f"https://video.startgame/{i}",
        "duration_seconds": random.randint(180, 5400),
        "views": random.randint(0, 200000),
        "published_at": published_at
    })

write_csv("videos.csv", ["id","content_item_id","title","url","duration_seconds","views","published_at"], videos)

# ----------------------------
# ARTICLES (template-based)
# ----------------------------
article_title_templates = [
    "Обзор | {game}",
    "Разбор полётов | {game}",
    "{game}: стоит ли играть сегодня?",
    "Почему {game} до сих пор обсуждают",
    "Как {game} чувствуется спустя время",
    "Главные достоинства и недостатки {game}",
    "{game} — игра, о которой сложно молчать",
    "Чем {game} цепляет игроков",
    "Почему {game} запомнился аудитории",
    "Что пошло не так в {game}",
    "Взгляд со стороны: {game}",
    "{game}: сильные и слабые стороны",
    "Наследие {game} в современном геймдизайне",
    "Как {game} вписывается в жанр {genre}",
    "Разбираем {game} по частям",
    "{game} глазами игроков и критиков",
    "Почему вокруг {game} столько споров",
    "{game} — удачный эксперимент или провал?",
    "Чего {game} добился и где оступился",
    "Опыт прохождения {game}: ожидания и реальность"
]

article_intro = [
    "{game} — одна из тех игр, которые сложно пройти мимо. Проект сразу цепляет атмосферой и подачей.",
    "С первых минут {game} демонстрирует нестандартный подход к {mechanic}, выделяясь на фоне конкурентов.",
    "{developer} выпустили амбициозный проект под названием {game}, который вызвал немало споров.",
    "Для поклонников жанра {genre} выход {game} стал заметным событием.",
    "После релиза {game} быстро привлёк внимание как игроков, так и критиков.",
    "{game} — проект, о котором сложно говорить однозначно.",
    "Не каждая игра способна удержать внимание с первых часов, но {game} с этим справляется.",
    "На первый взгляд {game} может показаться типичным представителем жанра {genre}, но это лишь иллюзия.",
    "История разработки {game} оказалась не менее интересной, чем сама игра.",
    "{game} сразу даёт понять, что перед нами не самый простой проект."
]

article_gameplay = [
    "Геймплей {game} строится вокруг механики {mechanic}, которая раскрывается постепенно.",
    "Основные игровые системы в {game} кажутся знакомыми, но работают с интересными нюансами.",
    "Система взаимодействия с миром в {game} поощряет исследование.",
    "Боевая система в {game} проста на первый взгляд, но требует внимания к деталям.",
    "Разработчики сделали ставку на {mechanic}, что заметно влияет на темп игры.",
    "Игровой процесс в {game} регулярно подбрасывает новые ситуации.",
    "Механики {game} хорошо сочетаются между собой, создавая цельный опыт.",
    "Некоторые элементы геймплея в {game} могут показаться спорными.",
    "Игроку постоянно приходится адаптироваться к правилам {game}.",
    "Именно геймплей остаётся главным достоинством проекта."
]

article_pros = [
    "Плюсы: атмосферный мир, продуманный дизайн уровней, запоминающаяся подача.",
    "Плюсы: интересные механики, хорошая режиссура, качественный звук.",
    "Плюсы: сильный визуальный стиль и внимание к деталям.",
    "Плюсы: разнообразный геймплей и удачные дизайнерские решения.",
    "Плюсы: глубокая проработка мира и лора.",
    "Плюсы: высокая реиграбельность и вариативность подходов.",
    "Плюсы: грамотное сочетание сюжета и игрового процесса.",
    "Плюсы: стабильная работа ключевых механик.",
    "Плюсы: отличная атмосфера и темп повествования.",
    "Плюсы: интересные идеи, которые редко встречаются в жанре."
]

article_cons = [
    "Минусы: проблемы с оптимизацией на отдельных платформах.",
    "Минусы: некоторые механики раскрыты не полностью.",
    "Минусы: местами проседает темп повествования.",
    "Минусы: повторяющиеся задания ближе к финалу.",
    "Минусы: не всегда удобный интерфейс.",
    "Минусы: встречаются технические шероховатости.",
    "Минусы: отдельные элементы выглядят устаревшими.",
    "Минусы: спорные дизайнерские решения.",
    "Минусы: слабая проработка второстепенных персонажей.",
    "Минусы: игра не всегда объясняет свои правила."
]

article_conclusion = [
    "{game} оставляет в целом положительное впечатление, несмотря на ряд недостатков.",
    "{game} — не идеальный, но по-своему интересный проект.",
    "Игра найдёт свою аудиторию, особенно среди поклонников жанра {genre}.",
    "{game} определённо стоит внимания, если вас интересуют нестандартные решения.",
    "Проект получился спорным, но именно этим и запоминается.",
    "Несмотря на минусы, {game} способен подарить уникальный опыт.",
    "Это не универсальный хит, но крепкий представитель жанра.",
    "{game} остаётся в памяти благодаря своим сильным сторонам.",
    "Игра вызывает противоречивые эмоции, но равнодушным не оставляет.",
    "Проект заслуживает внимания, даже если он не лишён проблем."
]

articles = []
for i in range(1, ARTICLES_COUNT + 1):
    g = random.choice(games_rows)
    a = random.choice(authors)
    title_template = random.choice(article_title_templates)
    if "{series}" in title_template and not g.get("series"):
        title_template = "Разбор полётов | {game}"
    # pass placeholders — use mechanic/genre from game_genres mapping by picking random mapping if needed
    # locate a mechanic and genre from games_pairs/games_rows (we kept mechanic only in earlier drafts; now we embed small trait)
    mechanic = random.choice(["stealth","open-world exploration","fast-paced shooting","puzzle-solving","time manipulation","parkour"])
    genre = random.choice([x["name"] for x in genres])
    title = title_template.format(game=g["title"], series=(g.get("series") if isinstance(g, dict) else ""), developer=g.get("developer",""), mechanic=mechanic, genre=genre)
    intro = random.choice(article_intro).format(game=g["title"], developer=g.get("developer",""), mechanic=mechanic, genre=genre)
    gameplay_parts = [random.choice(article_gameplay).format(game=g["title"], mechanic=mechanic, genre=genre) for _ in range(random.choice([1,2]))]
    pros = random.choice(article_pros)
    cons = random.choice(article_cons)
    conclusion = random.choice(article_conclusion).format(game=g["title"], genre=genre)
    content = "\n\n".join([intro] + gameplay_parts + [pros, cons, conclusion])
    published_at = iso(rand_date())

    ci_id = content_item_id
    content_items.append({
        "id": ci_id,
        "type": "article",
        "author_id": a["id"],
        "created_at": published_at
    })
    content_item_id += 1

    articles.append({"id": i, "content_item_id": ci_id, "title": title, "content": content, "status": "published", "views": random.randint(0,120000), "published_at": published_at})
write_csv("articles.csv", ["id","content_item_id","title","content","status","views","published_at"], articles)

write_csv(
    "content_items.csv",
    ["id", "type", "author_id", "created_at"],
    content_items
)

# ----------------------------
# REVIEWS (unique user-game)
# ----------------------------
def clamp_rating(x):
    return max(0, min(10, int(round(x))))
review_pos = [
    "Игра впечатлила. Особенно механика и общая атмосфера.",
    "Отличный проект — провёл много часов и не пожалел.",
    "Затянуло с первых минут, сложно оторваться.",
    "Очень достойная реализация идеи, видно внимание к деталям.",
    "Геймплей разнообразный, мир интересно исследовать.",
    "Одна из лучших игр в своём жанре за последнее время.",
    "Приятно удивлён качеством исполнения и подачей.",
    "Сюжет оказался глубже, чем ожидал.",
    "Игра держит интерес до самого конца.",
    "Хороший баланс между сложностью и удовольствием от процесса.",
    "Отличная работа разработчиков, проект чувствуется цельным.",
    "Механики раскрываются постепенно и не надоедают.",
    "Визуальный стиль и звук отлично дополняют друг друга.",
    "Редкий случай, когда ожидания полностью оправдались.",
    "Прошёл на одном дыхании, обязательно перепройду."
]
review_neu = [
    "Неплохо, но есть заметные огрехи.",
    "Средняя игра: интересные идеи, но исполнение неоднородно.",
    "Можно пройти, но без особых эмоций.",
    "Местами увлекательно, местами откровенно скучно.",
    "Игра не плохая, но и ничего выдающегося.",
    "Чувствуется потенциал, который не до конца реализован.",
    "Геймплей нормальный, но быстро начинает повторяться.",
    "Сюжет подан слабо, хотя задумка неплохая.",
    "Есть удачные моменты, но в целом проект неровный.",
    "Подойдёт фанатам жанра, остальным — по желанию.",
    "Скорее на один раз, без желания возвращаться.",
    "Нормально, если брать со скидкой.",
    "Некоторые механики работают хорошо, другие — спорно.",
    "В целом неплохо, но ожидал большего.",
    "Игра оставила смешанные впечатления."
]
review_neg = [
    "Разочарование. Технические проблемы и скучный геймплей.",
    "Ожидал большего, механики выглядят сырыми.",
    "Быстро надоедает, нет мотивации продолжать.",
    "Плохая оптимизация сильно портит впечатление.",
    "Идея хорошая, но реализация подвела.",
    "Геймплей однообразный, изменений почти нет.",
    "Сюжет не зацепил, персонажи неинтересные.",
    "Проект выглядит недоделанным.",
    "Много багов, которые мешают нормально играть.",
    "Через пару часов стало откровенно скучно.",
    "Переоценённый проект, ожидал большего качества.",
    "Нет ощущения целостности, всё выглядит разрозненно.",
    "Механики не работают так, как должны.",
    "Игра не оправдала ожиданий.",
    "Удалил, не дойдя до середины."
]

reviews = []
used_pairs = set()
for i in range(1, REVIEWS_COUNT+1):
    while True:
        u = random.choice(users)
        g = random.choice(games_rows)
        pair = (u["id"], g["id"])
        if pair not in used_pairs:
            used_pairs.add(pair)
            break
    rating = clamp_rating(random.normalvariate(7,2))
    if rating >= 8:
        text = random.choice(review_pos)
    elif rating >= 5:
        text = random.choice(review_neu)
    else:
        text = random.choice(review_neg)
    reviews.append({"id": i, "user_id": u["id"], "game_id": g["id"], "rating": rating, "text": text, "created_at": iso(rand_date()), "is_approved": random.random() < 0.9})
write_csv("reviews.csv", ["id","user_id","game_id","rating","text","created_at","is_approved"], reviews)

# ----------------------------
# COMMENTS (article_id OR video_id must be NOT NULL, enforced here)
# ----------------------------
article_comments = [
    "Согласен с автором.",
    "Отличный разбор, спасибо.",
    "Интересная мысль, раньше так не смотрел.",
    "Хорошо подмечено, особенно про механику.",
    "Спорный момент, но аргументы понятны.",
    "Читается легко, понравилось.",
    "Не со всем согласен, но материал качественный.",
    "Автору респект за проделанную работу.",
    "Хотелось бы больше примеров из игры.",
    "Полезная статья, многое прояснило.",
    "Неплохой материал, но тема раскрыта не полностью.",
    "Есть над чем подумать.",
    "Интересный взгляд на проблему.",
    "Спасибо, было познавательно.",
    "Хороший анализ, без лишней воды."
]

video_comments = [
    "Классное видео!",
    "Полезный разбор, спасибо.",
    "Хорошая подача и монтаж.",
    "Смотрится легко, не заметил как прошло время.",
    "Отличное объяснение сложных моментов.",
    "Автор хорошо разбирается в теме.",
    "Информативно и по делу.",
    "Понравился формат, продолжай в том же духе.",
    "Наконец-то нормальный разбор.",
    "Ждал это видео, не разочаровало.",
    "Интересный выпуск, узнал много нового.",
    "Зашло, лайк.",
    "Местами затянуто, но в целом нормально.",
    "Хороший контент.",
    "Спасибо за видео!"
]

article_content_items = [
    a["content_item_id"] for a in articles
]
video_content_items = [
    v["content_item_id"] for v in videos
]

comments = []

for i in range(1, COMMENTS_COUNT + 1):
    u = random.choice(users)

    if random.random() < 0.65:
        ci_id = random.choice(article_content_items)
        text = random.choice(article_comments)
    else:
        ci_id = random.choice(video_content_items)
        text = random.choice(video_comments)


    comments.append({
        "id": i,
        "user_id": u["id"],
        "content_item_id": ci_id,
        "text": text,
        "created_at": iso(rand_date())
    })

write_csv(
    "comments.csv",
    ["id", "user_id", "content_item_id", "text", "created_at"],
    comments
)

# ----------------------------
# AUDIT_LOG (simulate some INSERT/UPDATE/DELETE events)
# ----------------------------
audit_log = []
tables_for_audit = ["users","games","reviews","articles","videos","comments"]
for i in range(1, AUDIT_ENTRIES+1):
    user_ref = random.choice(users)["id"] if random.random() < 0.9 else None
    action = random.choice(["INSERT","UPDATE","DELETE"])
    table = random.choice(tables_for_audit)
    # choose a plausible record id depending on table
    if table == "users":
        record_id = random.randint(1, len(users))
    elif table == "games":
        record_id = random.randint(1, len(games_rows))
    elif table == "reviews":
        record_id = random.randint(1, len(reviews))
    elif table == "articles":
        record_id = random.randint(1, len(articles))
    elif table == "videos":
        record_id = random.randint(1, len(videos))
    else:
        record_id = random.randint(1, max(1, len(comments)))
    old_v = None
    new_v = None
    if action == "UPDATE":
        old_v = {"sample": "old"}
        new_v = {"sample": "new"}
    elif action == "INSERT":
        new_v = {"sample": "created"}
    elif action == "DELETE":
        old_v = {"sample": "deleted"}
    audit_log.append({
        "id": i,
        "user_id": user_ref,
        "action_type": action,
        "table_name": table,
        "record_id": record_id,
        "action_time": iso(rand_date()),
        "old_value": json.dumps(old_v) if old_v is not None else None,
        "new_value": json.dumps(new_v) if new_v is not None else None
    })
write_csv("audit_log.csv", ["id","user_id","action_type","table_name","record_id","action_time","old_value","new_value"], audit_log)


print("Generation finished. CSV files are in:", OUT_DIR)
for p in sorted(OUT_DIR.iterdir()):
    print("-", p.name)
