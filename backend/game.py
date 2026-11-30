from cards import Card
from cards import Deck
from collections import defaultdict
import itertools

class Player:
    def __init__(self, hand=None, face_up=None, face_down=None):
        if hand is None:
            hand = Deck()
        self.hand = hand
        if face_up is None:
            face_up = Deck()
        self.face_up = face_up
        if face_down is None:
            face_down = Deck()
        self.face_down = face_down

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
        self.phase = phase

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
    
    state.turn = (state.turn+1) % len(state.players)
    if all(len(i.face_up)==3 for i in state.players):
        state.phase="play"
        choose_first_player(state)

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

def play(state,pick):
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
    
    state.play_cards(pick)
    if playable == False:
        pick_up_pile(state)
        return False

    while len(player.hand) < 3:
        if len(state.draw_pile) == 0:
            break
        state.draw_card()

    next_turn = True
    if pick.cards[0].number == 2:
        next_turn = False
    repeats = state.discard_pile.repeats
    if pick.cards[0].number == 10 or repeats >= 4:
        state.bomb()
        next_turn = False

    if len(player.hand) == 0 and len(player.face_up) == 0 and len(player.face_down) == 0:
        state.winner = state.turn
        state.phase = "game over"
        return True

    if next_turn:
        state.turn = (state.turn+1) % len(state.players)
    return True

def pick_up_pile(state):
    state.players[state.turn].hand.add(state.discard_pile)
    state.discard_pile.cards = []
    state.turn = (state.turn+1) % len(state.players)

def risk(state):
    if len(state.draw_pile) == 0:
        raise ValueError("draw pile empty")
    draw = state.draw_pile.draw()
    if can_play(state,draw):
        state.players[state.turn].hand.add(draw)
        play(state,draw)
        return draw, True
    else:
        state.discard_pile.add(draw)
        pick_up_pile(state)
        return draw, False