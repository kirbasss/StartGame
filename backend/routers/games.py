from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from crud import (
    create_game, get_game, get_games, update_game, delete_game,
    add_genre_to_game, batch_import_games
)
from schemas import GameCreate, GameOut, GameUpdate, GameGenreCreate

router = APIRouter()

@router.post("/", response_model=GameOut, status_code=status.HTTP_201_CREATED)
def create_new_game(game: GameCreate, db: Session = Depends(get_db)):
    return create_game(db, game)

@router.get("/", response_model=List[GameOut])
def read_games(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_games(db, skip=skip, limit=limit)

@router.get("/{game_id}", response_model=GameOut)
def read_game(game_id: int, db: Session = Depends(get_db)):
    game = get_game(db, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return game

@router.put("/{game_id}", response_model=GameOut)
def update_existing_game(game_id: int, game_update: GameUpdate, db: Session = Depends(get_db)):
    updated = update_game(db, game_id, game_update)
    if not updated:
        raise HTTPException(status_code=404, detail="Game not found")
    return updated

@router.delete("/{game_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_game(game_id: int, db: Session = Depends(get_db)):
    if not delete_game(db, game_id):
        raise HTTPException(status_code=404, detail="Game not found")
    return None

@router.post("/{game_id}/genres", response_model=GameOut)  # можно вернуть обновлённую игру
def add_genre(game_id: int, genre_data: GameGenreCreate, db: Session = Depends(get_db)):
    return add_genre_to_game(db, game_id, genre_data)

# @router.post("/batch-import")
# def batch_import(games: List[GameCreate], db: Session = Depends(get_db)):
#     count = batch_import_games(db, games)
#     return {"message": f"Successfully imported {count} games"}