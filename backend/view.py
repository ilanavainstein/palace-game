from cards import Card
from game import turn_options, Record

def card_to_json(card):
    if card is None:
        return None
    if not isinstance(card, Card):
        raise ValueError("not a card")
    return {"number": card.number, "suit": card.suit}

def record_to_json(record):
    if record is None:
        return None
    if not isinstance(record, Record):
        raise ValueError("not a record")
    return {"player": record.player, "cards": [card_to_json(card) for card in (record.cards or [])], "success": record.success, 
            "action": record.action, "burned": record.burned, "reason_burned": record.reason_burned,
            "go_again": record.go_again, "picked_up": record.picked_up, "winner": record.winner}

def top_of_deck(deck):
    return deck.cards[-1] if deck.cards else None

def face_up_slots(player):
    return [card_to_json(c) if c in player.face_up.cards else None for c in player.face_up_slots]

def make_view(state, viewer=0):
    me = state.players[viewer]
    playing_str = None
    actions = []
    legal = []
    if state.winner is None:
        legal, actions, playing_str = turn_options(state, viewer)
        if playing_str != "face_down":
            legal = [[card_to_json(card) for card in cards] for cards in legal]
    return {"phase": state.phase,
            "turn": state.turn,
            "winner": state.winner,
            "you": {
                "hand": [card_to_json(card) for card in me.hand.cards],
                "face_up": [card_to_json(card) for card in me.face_up.cards],
                "face_up_slots": face_up_slots(me),
                "face_down_count": len(me.face_down)
            },
            "opponents": [
                {"index": index, "face_up": [card_to_json(card) for card in player.face_up.cards],
                 "face_up_slots": face_up_slots(player),
                 "hand_count": len(player.hand),
                 "face_down_count": len(player.face_down),} for index, player in enumerate(state.players) if index != viewer
            ],
            "draw_count": len(state.draw_pile),
            "discard": {"count": len(state.discard_pile), "top": card_to_json(top_of_deck(state.discard_pile)),
                        "effective": card_to_json(state.discard_pile.effective)},
            "bomb": {"count": len(state.bomb_pile), "top": card_to_json(top_of_deck(state.bomb_pile))},
            "legal_moves": legal,
            "actions": actions,
            "playing_deck": playing_str
            }