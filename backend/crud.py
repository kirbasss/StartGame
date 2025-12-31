from sqlalchemy.orm import Session
from sqlalchemy import text, func
from typing import List, Optional
from fastapi import HTTPException, status
from schemas import AuthorActivityReport, TopCommentedContent
import bcrypt

from models import (
    User, Game, Review, Author, Article, Video,
    GameGenre, GamePlatform, Genre, Platform, GameStats
)
from schemas import (
    UserCreate, UserUpdate, GameCreate, GameUpdate, ReviewCreate, ReviewUpdate,
    ArticleCreate, VideoCreate, GameGenreCreate, GamePlatformCreate
)

def hash_password(password: str) -> str:
    """
    Хэширует пароль с автоматической генерацией соли
    Возвращает bytes - но в БД мы сохраним как str
    """
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверка пароля при логине
    """
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# =========================================
# User CRUD
# =========================================
def get_user(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user: UserCreate) -> User:
    raw_password = user.password
    
    # Защита от слишком длинного пароля
    if len(raw_password.encode('utf-8')) > 72:
        raise HTTPException(
            status_code=400,
            detail="Пароль слишком длинный (максимум 72 символа)"
        )
    
    hashed_password = hash_password(raw_password)
    db_user = User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password,
        role="user"  # по умолчанию
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    db_user = get_user(db, user_id)
    if not db_user:
        return False
    db.delete(db_user)
    db.commit()
    return True


# =========================================
# Game CRUD + связи
# =========================================
def get_game(db: Session, game_id: int) -> Optional[Game]:
    return db.query(Game).filter(Game.id == game_id).first()


def get_games(db: Session, skip: int = 0, limit: int = 100) -> List[Game]:
    return db.query(Game).offset(skip).limit(limit).all()


def create_game(db: Session, game: GameCreate) -> Game:
    db_game = Game(**game.model_dump())
    db.add(db_game)
    db.commit()
    db.refresh(db_game)
    return db_game


def update_game(db: Session, game_id: int, game_update: GameUpdate) -> Optional[Game]:
    db_game = get_game(db, game_id)
    if not db_game:
        return None
    update_data = game_update.model_dump()(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_game, key, value)
    db.commit()
    db.refresh(db_game)
    return db_game


def delete_game(db: Session, game_id: int) -> bool:
    db_game = get_game(db, game_id)
    if not db_game:
        return False
    db.delete(db_game)
    db.commit()
    return True


# Пример добавления жанра к игре (N:M)
def add_genre_to_game(db: Session, game_id: int, genre_data: GameGenreCreate) -> GameGenre:
    db_link = GameGenre(
        game_id=game_id,
        genre_id=genre_data.genre_id,
        priority=genre_data.priority
    )
    db.add(db_link)
    db.commit()
    db.refresh(db_link)
    return db_link


# Аналогично для платформ
def add_platform_to_game(db: Session, game_id: int, platform_data: GamePlatformCreate) -> GamePlatform:
    db_link = GamePlatform(
        game_id=game_id,
        platform_id=platform_data.platform_id,
        release_date=platform_data.release_date,
        region=platform_data.region
    )
    db.add(db_link)
    db.commit()
    db.refresh(db_link)
    return db_link


# =========================================
# Review CRUD (триггер обновит game_stats автоматически)
# =========================================
def create_review(db: Session, review: ReviewCreate, user_id: int) -> Review:
    db_review = Review(
        user_id=user_id,
        game_id=review.game_id,
        rating=review.rating,
        text=review.text,
        is_approved=review.is_approved
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review


# =========================================
# Batch import пример (игры)
# =========================================
def batch_import_games(db: Session, games: List[GameCreate]) -> int:
    db_games = [Game(**game.model_dump()) for game in games]
    db.add_all(db_games)
    db.commit()
    return len(db_games)


# =========================================
# Пример транзакции на несколько таблиц
# Создать статью, создать content_item
# =========================================
def create_article_with_content(db: Session, article: ArticleCreate, author_id: int) -> Article:
    # Создаём content_item с author_id
    content_item = ContentItem(
        type="article",
        author_id=author_id,
        created_at=func.current_timestamp()
    )
    db.add(content_item)
    db.flush()  # чтобы получить id

    db_article = Article(
        content_item_id=content_item.id,
        title=article.title,
        content=article.content,
        status=article.status,
        views=article.views,
        published_at=article.published_at
    )
    db.add(db_article)
    db.commit()
    db.refresh(db_article)
    return db_article

def create_video_with_content(db: Session, video: VideoCreate, author_id: int) -> Video:
    # Создаём content_item с author_id
    content_item = ContentItem(
        type="video",
        author_id=author_id,
        created_at=func.current_timestamp()
    )
    db.add(content_item)
    db.flush()

    # Создаём видео без author_id
    db_video = Video(
        content_item_id=content_item.id,
        title=video.title,
        url=video.url,
        duration_seconds=video.duration_seconds,
        views=video.views,
        published_at=video.published_at
    )
    db.add(db_video)
    db.commit()
    db.refresh(db_video)
    return db_video

# =========================================
# Отчёты - вызов PG-функций
# =========================================
def get_top_games(db: Session, limit: int = 10) -> List[dict]:
    result = db.execute(text("SELECT * FROM startgame.fn_top_games(:limit)"), {"limit": limit})
    rows = result.mappings().fetchall()
    return [dict(row) for row in rows]


def get_subscriptions_report(db: Session, limit: int = 50) -> List[dict]:
    result = db.execute(text("SELECT * FROM startgame.fn_subscriptions_report(:limit)"), {"limit": limit})
    rows = result.mappings().fetchall()
    return [dict(row) for row in rows]


def get_author_activity(db: Session, limit: int = 20, offset: int = 0) -> List[AuthorActivityReport]:
    query = text("""
        SELECT
            author_id,
            username,
            articles_count,
            videos_count,
            articles_views_sum,
            videos_views_sum,
            (articles_views_sum + videos_views_sum) AS total_views
        FROM startgame.view_author_activity
        ORDER BY total_views DESC
        LIMIT :limit OFFSET :offset
    """)
    result = db.execute(query, {"limit": limit, "offset": offset})
    rows = result.mappings().fetchall()
    
    return [
        AuthorActivityReport(
            author_id=row["author_id"],
            username=row["username"],
            articles_count=row["articles_count"],
            videos_count=row["videos_count"],
            articles_views_sum=row["articles_views_sum"],
            videos_views_sum=row["videos_views_sum"],
            total_views=row["total_views"]
        )
        for row in rows
    ]


def get_top_commented_content(db: Session, limit: int = 20) -> List[TopCommentedContent]:
    query = text("""
        SELECT
            content_item_id,
            content_type,
            title,
            comments_count
        FROM startgame.view_top_commented_content
        ORDER BY comments_count DESC
        LIMIT :limit
    """)
    result = db.execute(query, {"limit": limit})
    rows = result.mappings().fetchall()
    
    return [
        TopCommentedContent(
            content_item_id=row["content_item_id"],
            content_type=row["content_type"],
            title=row["title"],
            comments_count=row["comments_count"]
        )
        for row in rows
    ]
