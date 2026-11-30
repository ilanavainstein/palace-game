from cards import Card, Deck
from game import Player, State, new_game, can_play, set_face_up, legal_moves, choose_first_player, play, count_all_cards, pick_up_pile, risk
import random

def test_3_players():
    state = new_game(3)
    assert len(state.players) == 3

def test_num_zones():
    state = new_game(3)
    for i in state.players:
        assert len(i.hand) == 6
        assert len(i.face_down) == 3

def test_left_in_draw():
    state = new_game(3)
    assert len(state.draw_pile) == 52 - len(state.players) * 9

def test_start_discard():
    state = new_game(3)
    assert isinstance(state.discard_pile, Deck)
    assert len(state.discard_pile) == 0

def test_no_repeats():
    state = new_game(3)
    cards = Deck()
    for player in state.players:
        cards.add(player.hand)
        cards.add(player.face_up)
        cards.add(player.face_down)
    cards.add(state.draw_pile)
    cards.add(state.discard_pile)
    cards.add(state.bomb_pile)

    cards_list = []
    for i in cards.cards:
        cards_list.append(str(i))
    cards_set = set()
    for i in cards_list:
        cards_set.add(i)

    assert len(cards_list) == len(cards_set)

def test_can_play():
    draw = Deck()
    deck = Deck()
    deck.add(Card(6,"spades"))
    state = State(2,draw,discard_pile=deck)
    assert can_play(state,Card(8,"spades")) == True
    assert can_play(state,Card(5,"hearts")) == False
    assert can_play(state,Card(10,"clubs")) == True
    
    deck.add(Card(7,"hearts"))
    state.discard_pile = deck
    assert can_play(state,Card(5,"hearts")) == True
    assert can_play(state,Card(8,"spades")) == False

    deck.add(Card(9,"spades"))
    state.discard_pile = deck
    assert can_play(state,Card(5,"hearts")) == True
    assert can_play(state,Card(8,"spades")) == False

    deck.add(Card(10,"diamonds"))
    state.discard_pile = deck
    assert can_play(state,Card(3,"hearts")) == True

def test_face_up():
    state = new_game(2)
    pick = Deck()
    for i in range(3):
        card = state.players[0].hand.cards[i]
        pick.add(card)
    set_face_up(state,pick)
    assert len(state.players[0].hand) == 3
    assert isinstance(state.players[0].face_up,Deck)
    assert len(state.players[0].face_up) == 3

def test_setup_next_turn():
    state = new_game(2)
    pick = Deck()
    for i in range(3):
        card = state.players[0].hand.cards[i]
        pick.add(card)
    set_face_up(state,pick)
    assert state.turn == 1
    assert state.phase == "setup"

def test_setup_complete():
    state = new_game(2)
    pick1 = Deck()
    for i in range(3):
        card = state.players[0].hand.cards[i]
        pick1.add(card)
    set_face_up(state,pick1)
    pick2 = Deck()
    for i in range(3):
        card = state.players[1].hand.cards[i]
        pick2.add(card)
    set_face_up(state,pick2)
    assert state.phase == "play"

def test_setup_complete_num():
    state = new_game(2)
    pick1 = Deck()
    for i in range(3):
        card = state.players[0].hand.cards[i]
        pick1.add(card)
    set_face_up(state,pick1)
    pick2 = Deck()
    for i in range(3):
        card = state.players[1].hand.cards[i]
        pick2.add(card)
    set_face_up(state,pick2)

    total = 0
    for player in state.players:
        for deck in (player.hand, player.face_up, player.face_down):
            total += len(deck)
    for deck in (state.discard_pile, state.draw_pile, state.bomb_pile):
        total += len(deck)
    assert total == 52

def test_legal_moves():
    players = [Player(), Player()]
    draw_pile = Deck()
    draw_pile.reset_full()
    players[0].hand.add(Deck([Card(5,"hearts"),Card(5,"spades"),Card(13,"clubs")]))
    draw_pile.draw(Deck([Card(5,"hearts"),Card(5,"spades"),Card(13,"clubs")]))
    state = State(players,draw_pile,phase="play")
    moves = legal_moves(state)
    assert len(moves) == 4
    assert isinstance(moves[0],Deck)

    state.players[0].hand.add(Card(5,"clubs"))
    state.draw_pile.draw(Card(5,"clubs"))
    moves = legal_moves(state)
    assert len(moves) == 8
    
    discard_pile = Deck()
    discard_pile.add(Card(6,"spades"))
    draw_pile.draw(Card(6,"spades"))
    state.discard_pile = discard_pile
    moves = legal_moves(state)
    assert len(moves) == 1

def test_legal_moves_setup():
    state = new_game(2)
    moves = legal_moves(state)
    assert len(moves) == 20

def test_legal_moves_face_down():
    draw = Deck()
    draw.reset_full()
    face_down = draw.draw(Deck([Card(3,"spades"),Card(4,"hearts"),Card(2,"clubs")]))
    players = [Player(face_down=face_down),Player()]
    state = State(players,draw,phase="play")
    moves = legal_moves(state)
    assert len(moves) == 3

def test_play_cards():
    state = new_game(2)
    cards = Deck(cards=[state.players[0].hand.cards[0],state.players[0].hand.cards[1]])
    state.play_cards(cards)
    assert len(state.players[state.turn].hand) == 4
    assert len(state.discard_pile) == 2
    assert count_all_cards(state) == 52

def test_first_player():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(8,"spades"),Card(9,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(6,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    hand3 = full_deck.draw(Deck([Card(3,"hearts"),Card(2,"hearts"),Card(14,"hearts")]))
    players = [Player(hand=hand1),Player(hand=hand2),Player(hand=hand3)]
    state = State(players,full_deck)
    choose_first_player(state)
    assert state.turn == 2

def test_first_player_tie():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(3,"spades"),Card(9,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(6,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    hand3 = full_deck.draw(Deck([Card(3,"hearts"),Card(2,"hearts"),Card(14,"hearts")]))
    players = [Player(hand=hand1),Player(hand=hand2),Player(hand=hand3)]
    state = State(players,full_deck)
    choose_first_player(state)
    assert state.turn == 0

def test_play():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(3,"spades"),Card(9,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(6,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    hand3 = full_deck.draw(Deck([Card(3,"hearts"),Card(2,"hearts"),Card(14,"hearts")]))
    discard = full_deck.draw(Deck([Card(3,"clubs")]))
    players = [Player(hand=hand1),Player(hand=hand2),Player(hand=hand3)]
    state = State(players,full_deck,discard_pile=discard,phase="play")
    choose_first_player(state)

    play(state,Card(9,"spades"))
    assert len(state.players[0].hand) == 3
    assert len(state.discard_pile) == 2
    assert count_all_cards(state) == 52

def test_play_bomb():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(8,"spades"),Card(9,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(6,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    hand3 = full_deck.draw(Deck([Card(3,"hearts"),Card(10,"hearts"),Card(14,"hearts")]))
    discard = full_deck.draw(Deck([Card(3,"clubs")]))
    players = [Player(hand=hand1),Player(hand=hand2),Player(hand=hand3)]
    state = State(players,full_deck,discard_pile=discard,phase="play")
    choose_first_player(state)

    play(state,Card(10,"hearts"))
    assert len(state.players[2].hand) == 3
    assert len(state.discard_pile) == 0
    assert len(state.bomb_pile) == 2
    assert state.turn == 2
    assert count_all_cards(state) == 52

def test_play_4_of_a_kind():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(3,"spades"),Card(8,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(3,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    hand3 = full_deck.draw(Deck([Card(3,"hearts"),Card(10,"hearts"),Card(14,"hearts")]))
    discard = full_deck.draw(Deck([Card(5,"hearts"),Card(3,"diamonds")]))
    players = [Player(hand=hand1),Player(hand=hand2),Player(hand=hand3)]
    state = State(players,full_deck,discard_pile=discard,phase="play")
    choose_first_player(state)

    play(state,Card(3,"spades"))
    play(state,Card(3,"clubs"))
    play(state, Card(3,"hearts"))
    assert len(state.discard_pile) == 0
    assert len(state.bomb_pile) == 5
    assert state.turn == 2
    assert count_all_cards(state) == 52

def test_no_refill():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(4,"spades"),Card(8,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(4,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    hand3 = full_deck.draw(Deck([Card(3,"hearts"),Card(10,"hearts"),Card(14,"hearts")]))
    players = [Player(hand=hand1),Player(hand=hand2),Player(hand=hand3)]
    state = State(players,Deck(),discard_pile=full_deck,phase="play")
    choose_first_player(state)

    play(state,Card(14,"hearts"))
    assert len(state.players[2].hand) == 2
    assert count_all_cards(state) == 52

def test_play_face_down_legal():
    full_deck = Deck()
    full_deck.reset_full()
    face_down1 = full_deck.draw(Deck([Card(14,"spades"),Card(8,"spades"),Card(13,"spades")]))
    face_down2 = full_deck.draw(Deck([Card(4,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    face_down3 = full_deck.draw(Deck([Card(3,"hearts"),Card(10,"hearts"),Card(14,"hearts")]))
    players = [Player(face_down=face_down1),Player(face_down=face_down2),Player(face_down=face_down3)]
    state = State(players,Deck(),discard_pile=full_deck,phase="play")

    play(state,Card(14,"spades"))
    assert len(state.discard_pile) == 44

def test_winner():
    full_deck = Deck()
    full_deck.reset_full()
    face_down1 = full_deck.draw(Deck([Card(14,"spades")]))
    face_down2 = full_deck.draw(Deck([Card(4,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    face_down3 = full_deck.draw(Deck([Card(3,"hearts"),Card(10,"hearts"),Card(14,"hearts")]))
    players = [Player(face_down=face_down1),Player(face_down=face_down2),Player(face_down=face_down3)]
    state = State(players,Deck(),discard_pile=full_deck,phase="play")

    play(state,Card(14,"spades"))
    assert state.winner == 0
    assert state.phase == "game over"
    assert count_all_cards(state) == 52

def test_face_down_fail():
    full_deck = Deck()
    full_deck.reset_full()
    face_down1 = full_deck.draw(Deck([Card(4,"spades")]))
    face_down2 = full_deck.draw(Deck([Card(4,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    face_down3 = full_deck.draw(Deck([Card(3,"hearts"),Card(10,"hearts"),Card(14,"hearts")]))
    players = [Player(face_down=face_down1),Player(face_down=face_down2),Player(face_down=face_down3)]
    state = State(players,Deck(),discard_pile=full_deck,phase="play",turn=0)

    play(state,Card(4,"spades"))
    assert len(state.discard_pile) == 0
    assert len(state.players[0].hand) == 46
    assert state.turn == 1
    assert state.winner == None
    assert count_all_cards(state) == 52

def test_count_cards():
    state = new_game(3)
    for player in state.players:
        pick = Deck()
        for i in range(3):
            card = player.hand.cards[i]
            pick.add(card)
        set_face_up(state,pick)
    assert count_all_cards(state) == 52

def test_risk():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(4,"spades"),Card(8,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(4,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    hand3 = full_deck.draw(Deck([Card(3,"hearts"),Card(4,"hearts"),Card(5,"hearts")]))
    players = [Player(hand=hand1),Player(hand=hand2),Player(hand=hand3)]
    discard = full_deck.draw(Deck([Card(6,"spades")]))
    state = State(players,full_deck,discard_pile=discard,phase="play",turn=2)
    assert state.draw_pile.cards[-1].number == 14
    risk(state)
    assert len(state.players[2].hand) == 3
    assert len(state.discard_pile) == 2
    assert count_all_cards(state) == 52

def test_risk_fail():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(4,"spades"),Card(8,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(4,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    hand3 = full_deck.draw(Deck([Card(3,"hearts"),Card(4,"hearts"),Card(5,"hearts")]))
    players = [Player(hand=hand1),Player(hand=hand2),Player(hand=hand3)]
    discard = full_deck.draw(Deck([Card(6,"spades")]))
    full_deck.draw(Card(3,"spades"))
    full_deck.add(Card(3,"spades"))
    state = State(players,full_deck,discard_pile=discard,phase="play",turn=2)
    assert state.draw_pile.cards[-1].number == 3
    risk(state)
    assert len(state.players[2].hand) == 5
    assert len(state.discard_pile) == 0
    assert count_all_cards(state) == 52

def test_game():
    state = new_game(4)
    for player in state.players:
        pick = Deck()
        for i in range(3):
            card = player.hand.cards[i]
            pick.add(card)
        set_face_up(state,pick)
    assert state.phase == "play"
    assert count_all_cards(state) == 52

    count = 0
    while state.winner is None:
        moves = legal_moves(state)
        if len(moves) == 0:
            pick = random.choice([1,2])
            if len(state.draw_pile) == 0: pick = 1
            if pick == 1: pick_up_pile(state)
            else: risk(state)
        else:
            pick = random.choice(moves)
            play(state,pick)
        assert count_all_cards(state) == 52

        count += 1
        if count > 10000:
            raise ValueError("game not over after 1000 turns")
    winner = state.players[state.winner]
    for deck in (winner.hand, winner.face_up, winner.face_down):
        assert len(deck) == 0

def generic_game():
    full_deck = Deck()
    full_deck.reset_full()
    hand1 = full_deck.draw(Deck([Card(4,"spades"),Card(8,"spades"),Card(13,"spades")]))
    hand2 = full_deck.draw(Deck([Card(4,"clubs"),Card(11,"clubs"),Card(12,"clubs")]))
    face_down1 = full_deck.draw(Deck([Card(5,"hearts"),Card(6,"hearts"),Card(7,"hearts")]))
    face_down2 = full_deck.draw(Deck([Card(2,"spades"),Card(3,"clubs"),Card(4,"hearts")]))
    face_up1 = full_deck.draw(Deck([Card(12,"spades"),Card(13,"hearts"),Card(2,"clubs")]))
    face_up2 = full_deck.draw(Deck([Card(8,"clubs"),Card(9,"clubs"),Card(10,"clubs")]))
    players = [Player(hand=hand1,face_up=face_up1,face_down=face_down1),Player(hand=hand2,face_up=face_up2,face_down=face_down2)]
    discard = full_deck.draw(Deck([Card(6,"spades"),Card(9,"hearts")]))
    state = State(players,full_deck,discard_pile=discard,phase="play",turn=1)
    return state