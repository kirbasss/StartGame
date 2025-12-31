from sqlalchemy import (
    Column, Integer, BigInteger, String, Text, Date, Boolean,
    ForeignKey, Enum, CheckConstraint, UniqueConstraint, JSON,
    Numeric, TIMESTAMP, func
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.dialects.postgresql import JSONB, ENUM as PGEnum
from datetime import datetime
import enum

Base = declarative_base()

# =========================================
# Python Enum-классы
# =========================================
class UserRoleEnum(str, enum.Enum):
    user = "user"
    admin = "admin"
    moderator = "moderator"

class AuthorStatusEnum(str, enum.Enum):
    active = "active"
    former = "former"

class ArticleStatusEnum(str, enum.Enum):
    draft = "draft"
    published = "published"

class AuditActionEnum(str, enum.Enum):
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"

class ContentTypeEnum(str, enum.Enum):
    article = "article"
    video = "video"


# =========================================
# Модели таблиц
# =========================================

class User(Base):
    __tablename__ = "users"
    __table_args__ = {'schema': 'startgame'}

    id = Column(BigInteger, primary_key=True)
    username = Column(String(100), nullable=False, unique=True)
    email = Column(String(200), nullable=False, unique=True)
    password_hash = Column(Text, nullable=False)
    role = Column(PGEnum(UserRoleEnum, name="user_role_enum"), nullable=False, server_default="user")
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())
    is_blocked = Column(Boolean, nullable=False, server_default="false")

    # Связи
    author = relationship("Author", uselist=False, back_populates="user", cascade="all, delete")
    reviews = relationship("Review", back_populates="user")
    comments = relationship("Comment", back_populates="user")


class Author(Base):
    __tablename__ = "authors"
    __table_args__ = {'schema': 'startgame'}

    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('startgame.users.id', ondelete="CASCADE"), nullable=False, unique=True)
    bio = Column(Text)
    followers_count = Column(Integer, nullable=False, server_default="0")
    status = Column(PGEnum(AuthorStatusEnum, name="author_status_enum"), nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())

    # Связи
    user = relationship("User", back_populates="author")
    subscriptions = relationship("Subscription", back_populates="author")
    articles = relationship("Article", back_populates="author")
    videos = relationship("Video", back_populates="author")
    content_items = relationship("ContentItem", back_populates="author")

    __table_args__ = (
        CheckConstraint('followers_count >= 0', name='check_followers_count_non_negative'),
        {'schema': 'startgame'}
    )


class Subscription(Base):
    __tablename__ = "subscriptions"
    __table_args__ = (
        UniqueConstraint('user_id', 'author_id', name='uq_subscription'),
        {'schema': 'startgame'}
    )

    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('startgame.users.id', ondelete="CASCADE"), nullable=False)
    author_id = Column(BigInteger, ForeignKey('startgame.authors.id', ondelete="CASCADE"), nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())

    # Связи
    user = relationship("User")
    author = relationship("Author", back_populates="subscriptions")


class Game(Base):
    __tablename__ = "games"
    __table_args__ = {'schema': 'startgame'}

    id = Column(BigInteger, primary_key=True)
    title = Column(String(200), nullable=False, unique=True)
    description = Column(Text)
    release_date = Column(Date)
    developer = Column(String(200))

    # Связи
    genres = relationship("GameGenre", back_populates="game")
    platforms = relationship("GamePlatform", back_populates="game")
    reviews = relationship("Review", back_populates="game")
    stats = relationship("GameStats", uselist=False, back_populates="game")


class Genre(Base):
    __tablename__ = "genres"
    __table_args__ = {'schema': 'startgame'}

    id = Column(BigInteger, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(Text)

    games = relationship("GameGenre", back_populates="genre")


class GameGenre(Base):
    __tablename__ = "game_genres"
    __table_args__ = (
        UniqueConstraint('game_id', 'genre_id', name='uq_game_genre'),
        CheckConstraint('priority >= 0', name='check_priority_non_negative'),
        {'schema': 'startgame'}
    )

    id = Column(BigInteger, primary_key=True)
    game_id = Column(BigInteger, ForeignKey('startgame.games.id', ondelete="CASCADE"), nullable=False)
    genre_id = Column(BigInteger, ForeignKey('startgame.genres.id', ondelete="CASCADE"), nullable=False)
    priority = Column(Integer, nullable=False, server_default="0")

    game = relationship("Game", back_populates="genres")
    genre = relationship("Genre", back_populates="games")


class Platform(Base):
    __tablename__ = "platforms"
    __table_args__ = (
        CheckConstraint('release_year >= 1970', name='check_release_year'),
        {'schema': 'startgame'}
    )

    id = Column(BigInteger, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    manufacturer = Column(String(100))
    release_year = Column(Integer)
    description = Column(Text)

    games = relationship("GamePlatform", back_populates="platform")


class GamePlatform(Base):
    __tablename__ = "game_platforms"
    __table_args__ = (
        UniqueConstraint('game_id', 'platform_id', name='uq_game_platform'),
        {'schema': 'startgame'}
    )

    id = Column(BigInteger, primary_key=True)
    game_id = Column(BigInteger, ForeignKey('startgame.games.id', ondelete="CASCADE"), nullable=False)
    platform_id = Column(BigInteger, ForeignKey('startgame.platforms.id', ondelete="CASCADE"), nullable=False)
    release_date = Column(Date)
    region = Column(String(100))

    game = relationship("Game", back_populates="platforms")
    platform = relationship("Platform", back_populates="games")


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint('user_id', 'game_id', name='uq_user_game_review'),
        CheckConstraint('rating BETWEEN 0 AND 10', name='check_rating_range'),
        {'schema': 'startgame'}
    )

    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('startgame.users.id', ondelete="CASCADE"), nullable=False)
    game_id = Column(BigInteger, ForeignKey('startgame.games.id', ondelete="CASCADE"), nullable=False)
    rating = Column(Integer, nullable=False)
    text = Column(Text)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())
    is_approved = Column(Boolean, nullable=False, server_default="false")

    user = relationship("User", back_populates="reviews")
    game = relationship("Game", back_populates="reviews")


class ContentItem(Base):
    __tablename__ = "content_items"
    __table_args__ = {'schema': 'startgame'}

    id = Column(BigInteger, primary_key=True)
    type = Column(PGEnum(ContentTypeEnum, name="content_type_enum"), nullable=False)
    author_id = Column(BigInteger, ForeignKey('startgame.authors.id', ondelete="CASCADE"), nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())

    author = relationship("Author")
    article = relationship("Article", uselist=False, back_populates="content_item")
    video = relationship("Video", uselist=False, back_populates="content_item")
    comments = relationship("Comment", back_populates="content_item")


class Article(Base):
    __tablename__ = "articles"
    __table_args__ = (
        CheckConstraint('views >= 0', name='check_views_non_negative'),
        {'schema': 'startgame'}
    )

    id = Column(BigInteger, primary_key=True)
    content_item_id = Column(BigInteger, ForeignKey('startgame.content_items.id', ondelete="CASCADE"), unique=True, nullable=False)
    title = Column(String(300), nullable=False)
    content = Column(Text)
    status = Column(PGEnum(ArticleStatusEnum, name="article_status_enum"), nullable=False)
    views = Column(Integer, nullable=False, server_default="0")
    published_at = Column(TIMESTAMP)

    content_item = relationship("ContentItem", back_populates="article")


class Video(Base):
    __tablename__ = "videos"
    __table_args__ = (
        CheckConstraint('views >= 0', name='check_video_views_non_negative'),
        CheckConstraint('duration_seconds >= 0', name='check_duration_non_negative'),
        {'schema': 'startgame'}
    )

    id = Column(BigInteger, primary_key=True)
    content_item_id = Column(BigInteger, ForeignKey('startgame.content_items.id', ondelete="CASCADE"), unique=True, nullable=False)
    title = Column(String(300), nullable=False)
    url = Column(Text, nullable=False)
    duration_seconds = Column(Integer)
    views = Column(Integer, nullable=False, server_default="0")
    published_at = Column(TIMESTAMP)

    content_item = relationship("ContentItem", back_populates="video")


class Comment(Base):
    __tablename__ = "comments"
    __table_args__ = {'schema': 'startgame'}

    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('startgame.users.id', ondelete="CASCADE"), nullable=False)
    content_item_id = Column(BigInteger, ForeignKey('startgame.content_items.id', ondelete="CASCADE"), nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())

    user = relationship("User", back_populates="comments")
    content_item = relationship("ContentItem", back_populates="comments")


class AuditLog(Base):
    __tablename__ = "audit_log"
    __table_args__ = {'schema': 'startgame'}

    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey('startgame.users.id', ondelete="SET NULL"))
    action_type = Column(PGEnum(AuditActionEnum, name="audit_action_enum"), nullable=False)
    table_name = Column(String(100), nullable=False)
    record_id = Column(BigInteger, nullable=False)
    action_time = Column(TIMESTAMP, nullable=False, server_default=func.current_timestamp())
    old_value = Column(JSONB)
    new_value = Column(JSONB)


class GameStats(Base):
    __tablename__ = "game_stats"
    __table_args__ = (
        CheckConstraint('reviews_count >= 0', name='check_reviews_count_non_negative'),
        {'schema': 'startgame'}
    )

    game_id = Column(BigInteger, ForeignKey('startgame.games.id', ondelete="CASCADE"), primary_key=True)
    reviews_count = Column(Integer, nullable=False, server_default="0")
    avg_rating = Column(Numeric(4, 2))  # NULL разрешён по умолчанию

    game = relationship("Game", back_populates="stats")