from cards import Card, Deck
from game import legal_moves, new_game, set_face_up, can_play, play, pick_up_pile, risk
from bots import bot_choose
import copy

def ask(prompt, options, mandatory=None):
    while True:
        try:
            string = input(prompt)
            if string == "q":
                return None
            cards = [int(card) for card in string.split()]
        except ValueError:
            print("Type number(s) separated by a space")
            continue
        if mandatory is not None:
            if len(cards) != mandatory:
                print(f"Pick {mandatory} options")
                continue
        if len(cards) == 0:
            print("Pick an option")
            continue
        if len({num for num in cards}) != len(cards):
            print("Don't repeat numbers")
            continue
        out_of_range = [num for num in cards if num < 1 or num > options]
        if len(out_of_range) > 0:
            for num in out_of_range:
                print(f"{num} not an option")
            continue
        cards = [n-1 for n in cards]
        return cards

def display(state):
    print()
    for player in range(1,len(state.players)):
        print(f"Player {player}:")
        print(f"{len(state.players[player].face_down)} face-down cards")
        if len(state.players[player].face_up) > 0:
            for card in state.players[player].face_up.cards:
                print(card, end="\t")
            print()
        else:
            print("0 face-up cards")
        print(f"{len(state.players[player].hand)} cards in hand\n")

    print(f"{len(state.draw_pile)} cards in draw pile")
    if len(state.discard_pile) > 0:
        print("discard pile:",end="\t")
        top = state.discard_pile.cards[-1]
        if top.number != 9:
            print(f"{top}\t({len(state.discard_pile)} cards)")
        else:
            effective = "nothing"
            for n in reversed(state.discard_pile.cards):
                if n.number == 9:
                    continue
                else:
                    effective = n
                    break
            print(f"{top} (over {effective})\t({len(state.discard_pile)} cards)")
    else:
        print("0 cards in discard pile")
    print(f"{len(state.bomb_pile)} cards in bomb pile\n")

    print("your cards:")
    if len(state.players[0].hand) == 0 and len(state.players[0].face_up) == 0:
        for i in range(len(state.players[0].face_down)):
            print(i+1, end="\t")
        print()
    else:
        print(f"{len(state.players[0].face_down)} face-down cards")
    if len(state.players[0].hand) == 0:
        if len(state.players[0].face_up) > 0:
            for card in range(len(state.players[0].face_up.cards)):
                print(f"{card+1}: {state.players[0].face_up.cards[card]}", end="\t")
            print()
        else:
            print("0 face-up cards")
    else:    
        if len(state.players[0].face_up) > 0:
            for card in state.players[0].face_up.cards:
                print(card, end="\t")
            print()
        else:
            print("0 face-up cards")
    for card in range(len(state.players[0].hand.cards)):
        print(f"{card+1}: {state.players[0].hand.cards[card]}", end="\t")
    print()
    print()

def game(num_players):
    state = new_game(num_players)
    display(state)
    face_up_index = ask("Pick 3 cards from your hand to put face-up: ",len(state.players[0].hand))
    if face_up_index is None: return # quit
    face_up_choice = [state.players[0].hand.cards[i] for i in face_up_index]
    set_face_up(state,Deck(face_up_choice))
    display(state)
    for bot in state.players[1:]:
        input()
        face_up_choice_bot = bot_choose(state)
        set_face_up(state,face_up_choice_bot)
        display(state)
    print("Setup complete. Let's play!")

    first = state.turn
    if first == 0:
        print("You start!")
    else:
        print(f"Player {first} starts.")

    while state.winner is None:
        if len(legal_moves(state)) > 0:
            if len(state.players[state.turn].hand) > 0 or len(state.players[state.turn].face_up) > 0: # playing from hand or face-up
                if state.turn == 0:
                    pick = Deck()
                    while True:
                        pick_index = ask("Pick a card/cards: ",len(state.players[0].playing_deck()),3)
                        if pick_index is None: return # quit
                        pick = Deck([state.players[0].playing_deck().cards[i] for i in pick_index])
                        if pick not in legal_moves(state):
                            print("Not a legal move")
                            continue
                        else:break
                else:
                    pick = bot_choose(state)
                    input()
                    if len(pick) == 1:
                        print(f"Player {state.turn} plays {pick.cards[0]}.")
                    elif len(pick) == 2:
                        print(f"Player {state.turn} plays {pick.cards[0]} and {pick.cards[1]}.")
                    elif len(pick) == 3:
                        print(f"Player {state.turn} plays {pick.cards[0]}, {pick.cards[1]},and {pick.cards[2]}.")
                    elif len(pick) == 4:
                        print(f"Player {state.turn} plays {pick.cards[0]}, {pick.cards[1]}, {pick.cards[2]}, and {pick.cards[3]}.")
                four_of_a_kind = False
                deck_copy = copy.deepcopy(state.discard_pile)
                deck_copy.add(pick)
                if deck_copy.repeats >= 4:
                    four_of_a_kind = True
                
            else: # playing from face-down
                if state.turn == 0:
                    pick_index = ask("Pick a card: ",len(state.players[0].face_down),1)
                    if pick_index is None: return # quit
                    pick_index = pick_index[0]
                    pick = state.players[0].face_down.cards[pick_index]
                else:
                    pick = bot_choose(state).cards[0]
                    input()

                four_of_a_kind = False
                deck_copy = copy.deepcopy(state.discard_pile)
                deck_copy.add(pick)
                if deck_copy.repeats >= 4:
                    four_of_a_kind = True

                if can_play(state,pick):
                    if state.turn == 0:
                        print(f"You picked {pick}, success!")
                    else:
                        print(f"Player {state.turn} picked {pick}, success!")
                else:
                    if state.turn == 0:
                        print(f"You picked {pick}, pick up!")
                    else:
                        print(f"Player {state.turn} picked {pick}, picks up!")
            if isinstance(pick, Card):
                number = pick.number
            else:
                number = pick.cards[-1].number
            if number == 10:
                if state.turn == 0:
                    print("Bomb! Go again.")
                else:
                    print(f"Bomb! Player {state.turn} goes again.")
            elif number == 2:
                if state.turn == 0:
                    print("Reset! Go again.")
                else:
                    print(f"Reset! Player {state.turn} goes again.")
            elif four_of_a_kind:
                if state.turn == 0:
                    print(f"4 of a kind! Go again.")
                else:
                    print(f"4 of a kind! Player {state.turn} goes again.")

            play(state,pick)
            display(state)

        else: # no legal moves
            if len(state.draw_pile) > 0:
                if state.turn == 0:
                    pick = ask("No legal moves. Do you want to pick up (enter 1) or risk (enter 2)? ",options=2,mandatory=1)
                    if pick is None: return
                    pick = pick[0]
                else:
                    pick = bot_choose(state)
                    input()
                    if pick == "pick up":
                        pick = 0
                    elif pick == "risk":
                        pick = 1
                if pick == 0:
                    if state.turn != 0:
                        print(f"Player {state.turn} picks up!")
                    pick_up_pile(state)
                elif pick == 1:
                    draw = state.draw_pile.cards[-1]
                    if can_play(state,draw):
                        if state.turn == 0:
                            print(f"You picked {draw}, success!")
                        else:
                            print(f"Player {state.turn} picked {draw}, success!")
                    else:
                        if state.turn == 0:
                            print(f"You picked {draw}, pick up!")
                        else:
                            print(f"Player {state.turn} picked {draw}, picks up!")

                    four_of_a_kind = False
                    deck_copy = copy.deepcopy(state.discard_pile)
                    deck_copy.add(draw)
                    if deck_copy.repeats >= 4:
                        four_of_a_kind = True
                    if draw.number == 10:
                        if state.turn == 0:
                            print("Bomb! Go again.")
                        else:
                            print(f"Bomb! Player {state.turn} goes again.")
                    elif draw.number == 2:
                        if state.turn == 0:
                            print("Reset! Go again.")
                        else:
                            print(f"Reset! Player {state.turn} goes again.")
                    elif four_of_a_kind:
                        if state.turn == 0:
                            print(f"4 of a kind! Go again.")
                        else:
                            print(f"4 of a kind! Player {state.turn} goes again.")
                    risk(state)
                display(state)
            else:
                if state.turn == 0:
                    print("No legal moves, pick up.")
                else:
                    print(f"No legal moves, Player {state.turn} picks up.")
                pick_up_pile(state)

    if state.winner == 0:
        print("You win!")
    else:
        print(f"Player {state.winner} wins!")

game(2)