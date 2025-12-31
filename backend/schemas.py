from pydantic import BaseModel, EmailStr, Field, HttpUrl
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

# =========================================
# ENUM для Pydantic (дублируем, чтобы валидировать вход)
# =========================================
class UserRoleEnum(str, Enum):
    user = "user"
    admin = "admin"
    moderator = "moderator"

class AuthorStatusEnum(str, Enum):
    active = "active"
    former = "former"

class ArticleStatusEnum(str, Enum):
    draft = "draft"
    published = "published"

class ContentTypeEnum(str, Enum):
    article = "article"
    video = "video"

class AuditActionEnum(str, Enum):
    INSERT = "INSERT"
    UPDATE = "UPDATE"
    DELETE = "DELETE"


# =========================================
# Базовые схемы с общими полями
# =========================================
class UserBase(BaseModel):
    username: str = Field(..., max_length=100)
    email: EmailStr = Field(..., max_length=200)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=72, description="Пароль от 8 до 72 символов")

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    role: Optional[UserRoleEnum] = None
    is_blocked: Optional[bool] = None

class UserOut(UserBase):
    id: int
    role: UserRoleEnum
    created_at: datetime
    is_blocked: bool

    class Config:
        from_attributes = True  # позволяет создавать из ORM-объектов


class AuthorBase(BaseModel):
    bio: Optional[str] = None
    status: AuthorStatusEnum

class AuthorCreate(AuthorBase):
    user_id: int

class AuthorOut(AuthorBase):
    id: int
    user_id: int
    followers_count: int
    created_at: datetime
    user: UserOut  # вложенный пользователь

    class Config:
        from_attributes = True


class GameBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: Optional[str] = None
    release_date: Optional[date] = None
    developer: Optional[str] = Field(None, max_length=200)

class GameCreate(GameBase):
    pass

class GameUpdate(GameBase):
    title: Optional[str] = Field(None, max_length=200)

class GameOut(GameBase):
    id: int

    class Config:
        from_attributes = True


class GenreBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str] = None

class GenreCreate(GenreBase):
    pass

class GenreOut(GenreBase):
    id: int

    class Config:
        from_attributes = True


class PlatformBase(BaseModel):
    name: str = Field(..., max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=100)
    release_year: Optional[int] = Field(None, ge=1970)
    description: Optional[str] = None

class PlatformCreate(PlatformBase):
    pass

class PlatformOut(PlatformBase):
    id: int

    class Config:
        from_attributes = True


class ReviewBase(BaseModel):
    rating: int = Field(..., ge=0, le=10)
    text: Optional[str] = None
    is_approved: bool = False

class ReviewCreate(ReviewBase):
    game_id: int

class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=0, le=10)
    text: Optional[str] = None
    is_approved: Optional[bool] = None

class ReviewOut(ReviewBase):
    id: int
    user_id: int
    game_id: int
    created_at: datetime
    user: Optional[UserOut] = None
    game: Optional[GameOut] = None

    class Config:
        from_attributes = True


class ArticleBase(BaseModel):
    title: str = Field(..., max_length=300)
    content: Optional[str] = None
    status: ArticleStatusEnum
    views: int = Field(0, ge=0)
    published_at: Optional[datetime] = None

class ArticleCreate(ArticleBase):
    type: ContentTypeEnum = ContentTypeEnum.article  # фиксируем

class ArticleOut(ArticleBase):
    id: int
    content_item_id: int
    author_id: int
    author: Optional[AuthorOut] = None

    class Config:
        from_attributes = True


class VideoBase(BaseModel):
    title: str = Field(..., max_length=300)
    url: HttpUrl
    duration_seconds: Optional[int] = Field(None, ge=0)
    views: int = Field(0, ge=0)
    published_at: Optional[datetime] = None

class VideoCreate(VideoBase):
    type: ContentTypeEnum = ContentTypeEnum.video

class VideoOut(VideoBase):
    id: int
    content_item_id: int
    author_id: int
    author: Optional[AuthorOut] = None

    class Config:
        from_attributes = True


class CommentBase(BaseModel):
    text: str

class CommentCreate(CommentBase):
    content_item_id: int

class CommentOut(CommentBase):
    id: int
    user_id: int
    content_item_id: int
    created_at: datetime
    user: Optional[UserOut] = None

    class Config:
        from_attributes = True

class ContentItemCreate(BaseModel):
    type: ContentTypeEnum
    author_id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class SubscriptionCreate(BaseModel):
    user_id: int
    author_id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# =========================================
# Схемы для N:M связей
# =========================================
class GameGenreCreate(BaseModel):
    genre_id: int
    priority: int = Field(0, ge=0)

class GamePlatformCreate(BaseModel):
    platform_id: int
    release_date: Optional[date] = None
    region: Optional[str] = Field(None, max_length=100)


# =========================================
# Схемы для отчётов (на основе функций и view)
# =========================================
class TopGameReport(BaseModel):
    rank: int
    game_id: int
    title: str
    avg_rating: Optional[float] = None
    reviews_count: int

class SubscriptionsReport(BaseModel):
    subscriber: str
    author: str
    subscribe_date: datetime

class GameRatingView(BaseModel):
    game_id: int
    title: str
    avg_rating: Optional[float] = None
    reviews_count: int

class AuthorActivityView(BaseModel):
    author_id: int
    username: str
    articles_count: int
    videos_count: int
    articles_views_sum: int
    videos_views_sum: int


class AuthorActivityReport(BaseModel):
    author_id: int
    username: str
    articles_count: int
    videos_count: int
    articles_views_sum: int
    videos_views_sum: int
    total_views: int

    class Config:
        from_attributes = True


class TopCommentedContent(BaseModel):
    content_item_id: int
    content_type: ContentTypeEnum
    title: Optional[str] = None
    comments_count: int

    class Config:
        from_attributes = True