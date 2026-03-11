from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.game import create_game, get_game
from app.models import ActionRequest, GamePhase

app = FastAPI(title="Texas Hold'em Poker API", version="1.0.0")

# CORS - allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class NewGameRequest(BaseModel):
    player_name: str = "Player"
    num_opponents: int = 3


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/game/new")
def new_game(request: NewGameRequest):
    """Create a new game and start the first round."""
    game = create_game(
        player_name=request.player_name,
        num_opponents=request.num_opponents,
    )
    game.start_new_round()
    return game.get_state_for_player()


@app.get("/api/game/{game_id}")
def get_game_state(game_id: str):
    """Get the current game state."""
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return game.get_state_for_player()


@app.post("/api/game/{game_id}/action")
def perform_action(game_id: str, action_request: ActionRequest):
    """Perform a player action."""
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    if game.state.phase in (GamePhase.FINISHED, GamePhase.WAITING):
        raise HTTPException(status_code=400, detail="Game is not in progress")

    game.perform_action(action_request.action, action_request.amount)
    return game.get_state_for_player()


@app.post("/api/game/{game_id}/new-round")
def new_round(game_id: str):
    """Start a new round in an existing game."""
    game = get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    game.start_new_round()
    return game.get_state_for_player()
