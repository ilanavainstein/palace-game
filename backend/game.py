from cards import Card
from cards import Deck
from collections import defaultdict
import itertools

class Player:
    def __init__(self, hand=None, face_up=None, face_down=None, face_up_slots=None):
        if hand is None:
            hand = Deck()
        self.hand = hand
        if face_up is None:
            face_up = Deck()
        self.face_up = face_up
        if face_down is None:
            face_down = Deck()
        self.face_down = face_down
        if face_up_slots is None:
            face_up_slots = []
        self.face_up_slots = face_up_slots


    def playing_deck(self):
        if len(self.hand) > 0:
            return self.hand
        if len(self.face_up) > 0:
            return self.face_up
        if len(self.face_down) > 0:
            return self.face_down
        return None

class State:
    def __init__(self,players,draw_pile,discard_pile=None,bomb_pile=None,turn=0,winner=None,phase="setup"):
        self.players = players
        self.draw_pile = draw_pile
        if discard_pile is None:
            discard_pile = Deck()
        self.discard_pile = discard_pile
        if bomb_pile is None:
            bomb_pile = Deck()
        self.bomb_pile = bomb_pile
        self.turn = turn
        self.winner = winner
        self.phase = phase # setup, play, game over

    def play_cards(self,cards):
        deck = self.players[self.turn].playing_deck()
        if deck is not None:
            deck.draw(cards)
            self.discard_pile.add(cards)
        else:
            raise ValueError("game over")

    def draw_card(self):
        if len(self.draw_pile) == 0:
            raise AssertionError("draw pile empty")
        card = self.draw_pile.draw()
        self.players[self.turn].hand.add(card)

    def bomb(self):
        self.bomb_pile.add(self.discard_pile)
        self.discard_pile.cards = []

class Record:
    def __init__(self,player,cards=None,success=True,action="play",burned=False,reason_burned=None,go_again=False,picked_up=0,winner=None):
        self.player = player
        if isinstance(cards,Deck):
            cards = cards.cards
            self.cards = list(cards)
        elif isinstance(cards,Card):
            self.cards = [cards]
        else: self.cards = cards
        self.success = success # for flips and risks
        self.action = action
        self.burned = burned
        self.reason_burned = reason_burned
        self.go_again = go_again
        self.picked_up = picked_up
        self.winner = winner

def count_all_cards(state): # used for testing
    count = 0
    for player in state.players:
        for deck in (player.hand, player.face_up, player.face_down):
            count += len(deck)
    for deck in (state.draw_pile, state.discard_pile, state.bomb_pile):
        count += len(deck)
    return count

def new_game(num_players):
    if num_players not in range(2,5):
        raise ValueError("must be between 2 - 4 players")
    
    players = []
    for i in range(num_players):
        players.append(Player())

    full_deck = Deck()
    full_deck.reset_full()
    full_deck.shuffle()

    face_downs = full_deck.deal(num_players, 3)
    for i in range(len(players)):
        players[i].face_down = face_downs[i]
    hands = full_deck.deal(num_players, 6)
    for i in range(len(players)):
        players[i].hand = hands[i]

    return State(players, full_deck)

def set_face_up(state,pick):
    if not isinstance(pick, Deck):
        raise ValueError("must choose a Deck")
    if len(pick) != 3:
        raise ValueError("must choose 3 cards")
    player = state.turn
    if state.phase != "setup":
        raise ValueError("not in setup")
    moves = legal_moves(state)
    if pick not in moves:
        raise ValueError("not an option")
    hand = state.players[player].hand
    face_up = state.players[player].face_up
    hand.draw(pick)
    face_up.add(pick)
    state.players[player].face_up_slots = list(pick.cards)

    record = Record(player, pick, action="setup")
    
    state.turn = (state.turn+1) % len(state.players)
    if all(len(i.face_up)==3 for i in state.players):
        state.phase="play"
        choose_first_player(state)

    return record

def choose_first_player(state):
    hands = []
    for player in state.players:
        hand = []
        for card in player.hand.cards:
            if card.number not in (2,10,7,9):
                hand.append(card.number)
            else:
                hand.append(15)
        hand.sort()
        hands.append(hand)
    state.turn = hands.index(min(hands))

def can_play(state, card):
    if isinstance(card,Deck):
        if all(n.number == card.cards[0].number for n in card.cards)==False:
            return False
        card = card.cards[-1]
    
    if card.number in (2,10,7,9):
        return True
    else:
        deck_value = state.discard_pile.value
        if deck_value == 7:
            return card.number <= 7
        else:
            return card.number >= deck_value

def legal_moves(state):
    player = state.players[state.turn]
    moves = []
    if state.winner is not None:
        return []
    if state.phase == "setup":
        for combo in itertools.combinations(player.hand.cards,3):
            moves.append(Deck(list(combo)))
        return moves
    zone = Deck()
    if len(player.hand) > 0:
        zone = player.hand
    elif len(player.face_up) > 0:
        zone = player.face_up
    elif len(player.face_down) > 0: # all face down cards are returned as 'legal moves' even if they aren't playable
        for card in player.face_down.cards:
            moves.append(Deck([card]))
        return moves
    else:
        return []

    options = [n for n in zone.cards if can_play(state,n)]
    groups = defaultdict(list)
    for n in options:
        groups[n.number].append(n)
    for repeat in groups.values():
       for j in range(1,len(repeat)+1):
           for combo in itertools.combinations(repeat,j):
               moves.append(Deck(list(combo)))
    return moves

def turn_options(state, viewer): # for the server: returns legal moves as a list of lists of cards, action, playing deck
    if state.turn != viewer:
        return [], [], None
    legal = legal_moves(state)
    if state.phase == "setup":
        return [deck.cards for deck in legal_moves(state)], ["setup"], "hand"
    playing_str = None
    if len(state.players[viewer].hand) > 0:
        playing_str = "hand"
    elif len(state.players[viewer].face_up) > 0:
        playing_str = "face_up"
    elif len(state.players[viewer].face_down) > 0:
        return [i for i in range(len(state.players[viewer].face_down))], ["flip"], "face_down"
    else: return [], [], None
    if legal:
        return [deck.cards for deck in legal], ["play"], playing_str
    else:
        if len(state.draw_pile) > 0:
            return [], ["pick up", "risk"], playing_str
        else:
            return [], ["pick up"], playing_str

def play(state,pick,action="play"):
    player = state.players[state.turn]
    if state.phase != "play":
        raise ValueError("not in play")
    if state.winner is not None:
        raise ValueError("game over")
    moves = legal_moves(state)
    if isinstance(pick,Card):
        pick = Deck(cards=[pick])
    if pick not in moves:
        raise ValueError("not a valid move")

    playable = True
    if len(player.hand) == 0 and len(player.face_up) == 0: # playing from face down cards
        playable = can_play(state,pick)
        action = "flip"
    
    state.play_cards(pick)
    if playable == False:
        record = Record(player=state.turn,cards=pick,success=False,action="flip",picked_up=len(state.discard_pile))
        pick_up_pile(state)
        return record

    while len(player.hand) < 3:
        if len(state.draw_pile) == 0:
            break
        state.draw_card()

    go_again = False
    burned = False
    reason_burned = None
    if pick.cards[0].number == 2:
        go_again = True
        burned = True
        reason_burned = "2"
    repeats = state.discard_pile.repeats
    if pick.cards[0].number == 10:
        state.bomb()
        go_again = True
        burned = True
        reason_burned = "10"
    elif repeats >= 4:
        state.bomb()
        go_again = True
        burned = True
        reason_burned = "4"

    winner = None
    if len(player.hand) == 0 and len(player.face_up) == 0 and len(player.face_down) == 0:
        state.winner = state.turn
        state.phase = "game over"
        winner = state.turn

    record = Record(player=state.turn,cards=pick,success=True,action=action,burned=burned,reason_burned=reason_burned,go_again=go_again,winner=winner)

    if not go_again:
        state.turn = (state.turn+1) % len(state.players)

    return record

def pick_up_pile(state,action="pick up",card=None):
    num_picked_up = len(state.discard_pile)
    state.players[state.turn].hand.add(state.discard_pile)
    state.discard_pile.cards = []
    record = Record(player=state.turn,cards=card,success=False,action=action,picked_up=num_picked_up)
    state.turn = (state.turn+1) % len(state.players)

    return record

def risk(state):
    if len(state.draw_pile) == 0:
        raise ValueError("draw pile empty")
    draw = state.draw_pile.draw()
    if can_play(state,draw):
        state.players[state.turn].hand.add(draw)
        record = play(state,draw,action="risk")
    else:
        state.discard_pile.add(draw)
        record = pick_up_pile(state,action="risk",card=draw)
    return record