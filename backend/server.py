from fastapi import FastAPI, HTTPException
import uuid
from pydantic import BaseModel
from cards import Card, Deck
from game import new_game, set_face_up
from bots import bot_choose
from view import make_view

app = FastAPI()

class CardIn(BaseModel):
    number: int
    suit: str

class SetupIn(BaseModel):
    cards: list[CardIn]

games = {}
VIEWER = 0

@app.post("/games")
def create_game(num_players: int=2):
    if num_players not in range(2,5):
        raise HTTPException(status_code=400,detail="Must be between 2 - 4 players")
    state = new_game(num_players)
    game_id = str(uuid.uuid4())
    games[game_id] = state
    return {"id": game_id, "state": make_view(state,viewer=VIEWER)}

@app.get("/games/{game_id}")
def get_game(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")
    state = games[game_id]
    return make_view(state, VIEWER)

@app.post("/games/{game_id}/setup")
def set_up(game_id: str, body: SetupIn):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")
    state = games[game_id]
    if state.phase!="setup":
        raise HTTPException(status_code=400, detail="Not in setup")
    if state.turn != VIEWER:
        raise HTTPException(status_code=400, detail="Not your turn")

    pairs = {(pick.number, pick.suit) for pick in body.cards}
    if len(body.cards)!=3 or len(pairs)!=3:
        raise HTTPException(status_code=400, detail="Pick exactly 3 different cards")

    setup_pick = Deck()
    for pick in body.cards:
        found = False
        for card in state.players[VIEWER].hand.cards:
            if card.number == pick.number and card.suit == pick.suit:
                setup_pick.add(card)
                found = True
                break
        if found == False:
            raise HTTPException(status_code=400, detail=f"{pick} not in hand")
    try:
        set_face_up(state, setup_pick)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    while state.phase == "setup" and state.turn != VIEWER:
        face_up_choice_bot = bot_choose(state)
        set_face_up(state, face_up_choice_bot)

    return make_view(state)
    