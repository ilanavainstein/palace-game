from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uuid
from pydantic import BaseModel
from cards import Deck
from game import new_game, set_face_up, turn_options, play, pick_up_pile, risk
from bots import bot_choose
from view import make_view, record_to_json

app = FastAPI()

class CardIn(BaseModel):
    number: int
    suit: str

class SetupIn(BaseModel):
    cards: list[CardIn]

class Play(BaseModel):
    cards: list[CardIn] = []
    position: int | None = None

games = {}
VIEWER = 0

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def run_bots(state):
    steps = []
    k = 0
    while state.turn != VIEWER and state.phase == "play":
        if k >= 1000:
            raise RuntimeError(f"run bots exceeded 1000 steps at turn={state.turn}")
        pick = bot_choose(state)
        if isinstance(pick, str):
            if pick == "pick up":
                steps.append(make_step(state, pick_up_pile(state)))
            elif pick == "risk":
                steps.append(make_step(state, risk(state)))
        else:
            steps.append(make_step(state, play(state, pick)))
        k += 1
    return steps

def make_step(state, record):
    return {"record": record_to_json(record), "state": make_view(state, VIEWER)}

@app.post("/games")
def create_game(num_players: int=2):
    if num_players not in range(2,5):
        raise HTTPException(status_code=400,detail="Must be between 2 - 4 players")
    state = new_game(num_players)
    game_id = str(uuid.uuid4())
    games[game_id] = state
    return {"id": game_id, "state": make_view(state,viewer=VIEWER), "records": []}

@app.get("/games/{game_id}")
def get_game(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")
    state = games[game_id]
    return make_view(state, VIEWER)

@app.post("/games/{game_id}/setup")
def set_up_endpoint(game_id: str, body: SetupIn):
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
        steps = [make_step(state, set_face_up(state, setup_pick))]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    while state.phase == "setup" and state.turn != VIEWER:
        face_up_choice_bot = bot_choose(state)
        steps.extend([make_step(state,set_face_up(state, face_up_choice_bot))])

    steps.extend(run_bots(state))
    return {"state": make_view(state), "steps": steps}

@app.post("/games/{game_id}/play")
def play_endpoint(game_id: str, body: Play):
    if game_id not in games:
        raise HTTPException(status_code=404, detail="Game not found")
    state = games[game_id]
    if state.phase != "play":
        raise HTTPException(status_code=400, detail="Not in play")
    if state.turn != VIEWER:
        raise HTTPException(status_code=400, detail="Not your turn")
    pairs = {(pick.number, pick.suit) for pick in body.cards}
    if len(body.cards)!=len(pairs):
        raise HTTPException(status_code=400, detail="Pick different cards")
    zone = state.players[VIEWER].playing_deck()
    if zone is None:
        raise HTTPException(status_code=400, detail="No cards to play")
    if zone == state.players[VIEWER].hand or zone == state.players[VIEWER].face_up:
        if not body.cards or body.position is not None:
            raise HTTPException(status_code=400, detail="Pick a card(s) in your hand or face-up")
        picks= []
        for pick in body.cards:
            found = False
            for card in zone.cards:
                if card.number == pick.number and card.suit == pick.suit:
                    picks.append(card)
                    found = True
                    break
            if found == False:
                raise HTTPException(status_code=400, detail=f"{pick.number} of {pick.suit} not in your playable cards")
    elif zone == state.players[VIEWER].face_down:
        if body.cards or body.position is None:
            raise HTTPException(status_code=400, detail="Pick a face-down card")
        if body.position < 1 or body.position > len(zone):
            raise HTTPException(status_code=400, detail=f"Pick a card between 1 and {len(zone)}")
        picks = [zone.cards[body.position-1]]
    try:
        steps = [make_step(state, play(state, Deck(picks)))]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    steps.extend(run_bots(state))
    return {"state": make_view(state), "steps": steps}
    
@app.post("/games/{game_id}/pick_up")
def pick_up_endpoint(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail = "Game not found")
    state = games[game_id]
    actions = turn_options(state, VIEWER)[1]
    if "pick up" not in actions:
        raise HTTPException(status_code=400, detail = "Can't pick up")
    if state.turn != VIEWER:
        raise HTTPException(status_code=400, detail="Not your turn")
    if state.phase != "play":
        raise HTTPException(status_code=400, detail="Not in play")

    try:
        steps = [make_step(state, pick_up_pile(state))]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    steps.extend(run_bots(state))
    return {"state": make_view(state), "steps": steps}

@app.post("/games/{game_id}/risk")
def risk_endpoint(game_id: str):
    if game_id not in games:
        raise HTTPException(status_code=404, detail = "Game not found")
    state = games[game_id]
    actions = turn_options(state, VIEWER)[1]
    if "risk" not in actions:
        raise HTTPException(status_code=400, detail = "Can't risk")
    if state.turn != VIEWER:
        raise HTTPException(status_code=400, detail="Not your turn")
    if state.phase != "play":
        raise HTTPException(status_code=400, detail="Not in play")

    try:
        steps = [make_step(state, risk(state))]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    steps.extend(run_bots(state))
    return {"state": make_view(state), "steps": steps}
