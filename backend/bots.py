from cards import Card, Deck
from game import legal_moves, set_face_up, pick_up_pile, can_play, risk
import random, math

def score_face_up(option):
    # the best strategy is to pick the 3 best cards
    scores = {3:3,4:4,5:5,6:6,8:8,11:11,12:12,13:13,14:14,7:15,9:15,2:16,10:16}
    score = 0
    for card in option.cards:
        score += scores[card.number]
    return score

def score_play(state, option):
    if len(state.players[state.turn].hand) == 0 and len(state.players[state.turn].face_up) == 0: # choosing randomly
        return 1

    # the best strategy is to prioritize 4-of-a-kind, then pick the lowest playable card, and to play multiple cards if possible
    if isinstance(option,Card):
        option = Deck([option])
    if not all(card.number == option.cards[0].number for card in option.cards):
        raise ValueError("invalid option, cards must be the same number")
    scores = {2:1,10:1,7:2,9:2,14:3,13:4,12:5,11:6,8:7,6:8,5:9,4:10,3:11}
    score = scores[option.cards[0].number]
    if option.cards[0].number not in (2,10,7,9):
        score = score * (1.2 ** len(option))
    else:
        score = score / (2 ** len(option))
    
    current_repeats = state.discard_pile.repeats
    if (state.discard_pile.value > 0 and option.cards[0].number == state.discard_pile.value and len(option) + current_repeats >= 4) or len(option) >= 4:
        score += 50
    return score
    
def bot_choose(state):
    options = legal_moves(state)
    if len(options) == 0:
        return bot_choose_risk(state)
    temperature = 1
    if state.phase == "setup":
        scores = [score_face_up(option) for option in options]
        temperature = 1.75
    elif state.phase == "play":
        scores = [score_play(state,option) for option in options]
        temperature = 0.73
    else:
        raise ValueError("nothing to play")
    weights = [math.exp((score - max(scores))/ temperature) for score in scores]
    pick = random.choices(options, weights=weights,k=1)[0]
    return pick

def risk_prob(state):
    p = 0
    full_deck = Deck()
    full_deck.reset_full()
    full_deck.draw(state.players[state.turn].hand)
    for player in state.players:
        full_deck.draw(player.face_up)
    memory = 3 # how many cards the bot remembers after they're covered
    if memory > 0:
        full_deck.draw(Deck(state.discard_pile.cards[-memory:]))
        full_deck.draw(Deck(state.bomb_pile.cards[-memory:]))
    playable = 0
    for card in full_deck.cards:
        if can_play(state,card):
            playable += 1
    if len(full_deck) == 0:
        raise ValueError("no unseen cards, pick up")
    p = playable / len(full_deck)
    return p

def bot_choose_risk(state):
    if len(legal_moves(state)) > 0:
        raise ValueError("legal move available")
    if len(state.draw_pile) == 0:
        return "pick up"
    else:
        p = risk_prob(state)
        score_pickup = -1 * len(state.discard_pile)
        score_risk = -(1-p) * (len(state.discard_pile)+1)
        temperature = 1
        weights = [math.exp(score / temperature) for score in (score_pickup, score_risk)]
        choice = random.choices([0,1],weights=weights,k=1)[0]
        if choice == 0:
            return "pick up"
        elif choice == 1:
            return "risk"