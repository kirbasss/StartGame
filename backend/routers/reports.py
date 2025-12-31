from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from crud import get_top_games, get_subscriptions_report, get_author_activity, get_top_commented_content
from schemas import TopGameReport, SubscriptionsReport, AuthorActivityReport, TopCommentedContent

router = APIRouter()


@router.get("/top-games", response_model=List[TopGameReport])
def top_games(limit: int = 10, db: Session = Depends(get_db)):
    return get_top_games(db, limit=limit)


@router.get("/subscriptions", response_model=List[SubscriptionsReport])
def subscriptions_report(limit: int = 50, db: Session = Depends(get_db)):
    return get_subscriptions_report(db, limit=limit)


@router.get("/authors-activity", response_model=List[AuthorActivityReport])
def author_activity_report(
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Аналитика по активности авторов: количество статей/видео и сумма просмотров
    """
    return get_author_activity(db, limit, offset)


@router.get("/top-commented",
            response_model=List[TopCommentedContent]
            )
def top_commented_content(
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    Топ самого комментируемого контента (статьи + видео)
    """
    return get_top_commented_content(db, limit)
