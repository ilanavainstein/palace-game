from bots import score_face_up, bot_choose, score_play, bot_choose_risk, risk_prob
from cards import Card, Deck
from game import Player, State, legal_moves, set_face_up
import math, random

def test_score_face_up():
    option1 = Deck([Card(14,"spades"),Card(2,"hearts"),Card(7,"clubs")])
    assert score_face_up(option1) == 45
    option2 = Deck([Card(3,"spades"),Card(4,"clubs"),Card(4,"hearts")])
    option3 = Deck([Card(8,"hearts"),Card(11,"spades"),Card(7,"diamonds")])
    assert score_face_up(option1) > score_face_up(option3)
    assert score_face_up(option3) > score_face_up(option2)

def test_set_face_up():
    full_deck = Deck()
    full_deck.reset_full()
    hand = full_deck.draw(Deck([Card(14,"spades"),Card(2,"hearts"),Card(7,"clubs"),Card(3,"hearts"),Card(3,"spades"),Card(4,"diamonds")]))
    players = [Player(hand),Player()]
    state = State(players,full_deck)
    pick = bot_choose(state)
    set_face_up(state,pick)
    assert len(state.players[0].face_up) == 3
    assert len(state.players[0].hand) == 3
    assert state.turn == 1

def test_set_face_up_choice():
    random.seed(0)
    full_deck = Deck()
    full_deck.reset_full()
    hand = full_deck.draw(Deck([Card(14,"spades"),Card(2,"hearts"),Card(7,"clubs"),Card(3,"hearts"),Card(3,"spades"),Card(4,"diamonds")]))
    players = [Player(hand),Player()]
    state = State(players,full_deck)

    choices = []
    trials = 200
    for i in range(trials):
        choice = bot_choose(state)
        choices.append(choice)
    correct = 0
    for choice in choices:
        if choice == Deck([Card(14,"spades"),Card(2,"hearts"),Card(7,"clubs")]):
            correct += 1
    assert correct / trials >= 0.9

def test_score_play():
    state = State([Player(Deck([Card(5,"clubs")])),Player()],Deck([Card(4,"spades"),Card(4,"clubs")]))
    option1 = Card(4,"hearts")
    option2 = Card(8,"hearts")
    option3 = Card(2,"hearts")
    option4 = Deck([Card(8,"hearts"),Card(8,"spades")])
    option5 = Deck([Card(4,"hearts"),Card(4,"diamonds")])
    option6 = Deck([Card(2,"hearts"),Card(2,"spades")])
    option7 = Deck([Card(8,"hearts"),Card(8,"spades")])
    assert score_play(state,option1) > score_play(state,option2)
    assert score_play(state,option2) > score_play(state,option3)
    assert score_play(state,option1) > score_play(state,option4)
    assert score_play(state,option1) < score_play(state,option5)
    assert score_play(state,option3) > score_play(state,option6)
    assert score_play(state,option2) < score_play(state,option7)

def test_play_choice():
    random.seed(0)
    full_deck = Deck()
    full_deck.reset_full()
    hand = full_deck.draw(Deck([Card(4,"spades"),Card(5,"clubs"),Card(2,"hearts"),Card(8,"diamonds"),Card(4,"hearts")]))
    discard = full_deck.draw(Deck([Card(3,"hearts")]))
    state = State([Player(hand),Player()],full_deck,discard,phase="play")

    assert Deck([Card(4,"spades"),Card(4,"hearts")]) in legal_moves(state)
    choices = []
    trials = 200
    for i in range(trials):
        choice = bot_choose(state)
        choices.append(choice)
    assert isinstance(choices[0],Deck)
    correct = 0
    for choice in choices:
        if choice == Deck([Card(4,"spades"),Card(4,"hearts")]):
            correct += 1
    assert correct / trials >= 0.9

def test_face_down_choice():
    random.seed(0)
    full_deck = Deck()
    full_deck.reset_full()
    face_down = full_deck.draw(Deck([Card(4,"spades"),Card(5,"clubs"),Card(2,"hearts")]))
    state = State([Player(face_down=face_down),Player()],full_deck,phase="play")

    choices = []
    trials = 500
    for i in range(trials):
        choice = bot_choose(state)
        choices.append(choice)
    picked_4 = 0
    for choice in choices:
        if choice == Deck([Card(4,"spades")]):
            picked_4 += 1
    assert picked_4 / trials > 0.26 and picked_4 / trials < 0.4

def test_risk_choice():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(4,"spades"),Card(8,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(4,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    face_down1 = full_deck.draw(Deck([Card(5,"hearts"),Card(6,"hearts"),Card(7,"hearts")]))
    face_down2 = full_deck.draw(Deck([Card(2,"spades"),Card(3,"clubs"),Card(4,"hearts")]))
    face_up1 = full_deck.draw(Deck([Card(12,"spades"),Card(13,"hearts"),Card(2,"clubs")]))
    face_up2 = full_deck.draw(Deck([Card(8,"clubs"),Card(9,"clubs"),Card(10,"clubs")]))
    players = [Player(hand=hand1,face_up=face_up1,face_down=face_down1),Player(hand=hand2,face_up=face_up2,face_down=face_down2)]
    discard = full_deck.draw(Deck([Card(6,"spades"),Card(9,"hearts"),Card(10,"spades"),Card(14,"hearts")]))
    state = State(players,full_deck,discard_pile=discard,phase="play")

    p = risk_prob(state)
    assert math.isclose(p,0.35)

    choices = []
    trials = 200
    for i in range(trials):
        choice = bot_choose_risk(state)
        choices.append(choice)
    risk = 0
    for choice in choices:
        if choice == "risk":
            risk += 1
    assert 0.63 <= risk / trials <= 0.73
    