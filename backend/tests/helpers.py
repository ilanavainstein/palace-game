from cards import Card, Deck
from game import State, Player

def make_state(num_players=2, hands=None, face_ups=None, face_downs=None,
               draw_pile=None, discard_pile=None, bomb_pile=None, phase="play", turn=0, winner=None): # hands, face_ups, face_downs must be 2d arrays
    players = []
    for i in range(num_players):
        players.append(Player())
    available = {}
    for card in range(2,15):
        available[card] = ["hearts", "diamonds", "spades", "clubs"]

    if hands is not None:
        if len(hands) > len(players):
            raise ValueError("Too many hands")
        for i in range(len(hands)):
            for card in hands[i]:
                if len(available[card])==0:
                    raise ValueError("Not an available card")
                suit = available[card].pop(0)
                players[i].hand.add(Card(card,suit))

    if face_ups is not None:
        if len(face_ups) > len(players):
            raise ValueError("Too many face-ups")
        for i in range(len(face_ups)):
            for card in face_ups[i]:
                if len(available[card])==0:
                    raise ValueError("Not an available card")
                suit = available[card].pop(0)
                players[i].face_up.add(Card(card,suit))

    if face_downs is not None:
        if len(face_downs) > len(players):
            raise ValueError("Too many face-downs")
        for i in range(len(face_downs)):
            for card in face_downs[i]:
                if len(available[card])==0:
                    raise ValueError("Not an available card")
                suit = available[card].pop(0)
                players[i].face_down.add(Card(card,suit))

    discard = Deck()
    if discard_pile is not None:
        for card in discard_pile:
            if len(available[card])==0:
                raise ValueError("Not an available card")
            suit = available[card].pop(0)
            discard.add(Card(card,suit))

    draw_top = Deck()
    if draw_pile is not None:
        for card in draw_pile:
            if len(available[card])==0:
                raise ValueError("Not an available card")
            suit = available[card].pop(0)
            draw_top.add(Card(card,suit))

    bomb_top = Deck()
    if bomb_pile is not None:
        for card in bomb_pile:
            if len(available[card])==0:
                raise ValueError("Not an available card")
            suit = available[card].pop(0)
            bomb_top.add(Card(card,suit))

    remaining = Deck()
    for num, suits in available.items():
        for suit in suits:
            remaining.add(Card(num,suit))

    listed_hands = len(hands) if hands is not None else 0
    for player in players[listed_hands:]:
        for i in range(3):
            if len(remaining) == 0:
                raise ValueError("No more cards left")
            card = remaining.cards.pop(0)
            player.hand.add(card)
    listed_face_up = len(face_ups) if face_ups is not None else 0
    for player in players[listed_face_up:]:
        for i in range(3):
            if len(remaining) == 0:
                raise ValueError("No more cards left")
            card = remaining.cards.pop(0)
            player.face_up.add(card)
    listed_face_down = len(face_downs) if face_downs is not None else 0
    for player in players[listed_face_down:]:
        for i in range(3):
            if len(remaining) == 0:
                raise ValueError("No more cards left")
            card = remaining.cards.pop(0)
            player.face_down.add(card)

    draw = Deck()
    bomb = Deck()
    if draw_pile != []:
        if len(remaining) > 0:
            draw.add(remaining)
        draw.add(draw_top)
    else:
        bomb.add(remaining)
    bomb.add(bomb_top)

    state = State(players, draw, discard, bomb, turn, winner, phase)
    return state