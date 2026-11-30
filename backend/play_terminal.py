from cards import Card, Deck
from game import Player, State, legal_moves, new_game, set_face_up, can_play, play, pick_up_pile, risk
from bots import bot_choose
import random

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
            print(f"{top} (value {state.discard_pile.value})\t({len(state.discard_pile)} cards)")
    else:
        print("0 cards in discard pile")
    print(f"{len(state.bomb_pile)} cards in bomb pile\n")

    print("your cards:")
    if len(state.players[0].hand) == 0 and len(state.players[0].face_up) == 0:
        print("1\t2\t3")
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
        if state.turn == 0:
            if len(legal_moves(state)) > 0:
                pick = Deck()
                if len(state.players[0].hand) == 0 and len(state.players[0].face_up) == 0:
                    pick_index = ask("Pick a card: ",len(state.players[0].face_down))[0]
                    if pick_index is None: return
                    pick = [state.players[0].face_down.cards[pick_index]]
                    if can_play(pick):
                        print(f"You picked {pick}. Success!")
                        card, face_down_success, four_in_a_row = play(state,pick)
                    else:
                        print(f"You picked {pick}. Pick up!")
                        pick_up_pile(state)
                else:
                    while True:
                        pick_index = ask("Pick a card/cards: ",len(state.players[0].playing_deck()))
                        if pick_index is None: return
                        pick = Deck([state.players[0].playing_deck().cards[i] for i in pick_index])
                        if pick not in legal_moves(state):
                            print("Not a legal move")
                            continue
                        else:break
                    card, face_down_success, four_in_a_row = play(state,pick)
                display(state)
                if pick.cards[-1].number == 10:
                    print("Bomb! Go again.")
                elif pick.cards[-1].number == 2:
                    print("Reset! Go again.")
                elif four_in_a_row:
                    print("4 of a kind! Go again.")
            else:
                if len(state.draw_pile) > 0:
                    pick = ask("No legal moves. Do you want to pick up (enter 1) or risk (enter 2)? ",options=2,mandatory=1)[0]
                    if pick is None: return
                    if pick == 0:
                        pick_up_pile(state)
                    elif pick == 1:
                        draw, face_down_success, four_in_a_row = risk(state)
                        if face_down_success:
                            print(f"You picked {draw}, success!")
                        else:
                            print(f"You picked {draw}, pick up!")
                else:
                    print("Pick up!")
                    input()
                    pick_up_pile(state)
                display(state)
        else:
            pick = bot_choose(state)
            if isinstance(pick,str):
                if pick == "pick up":
                    print(f"Player {state.turn} picks up.")
                    pick_up_pile(state)
                elif pick == "risk":
                    print(f"Player {state.turn} risks it!")
                    draw, face_down_success, four_in_a_row = risk(state)
                    if face_down_success:
                        print(f"Player {state.turn} picked {draw}, success!")
                    else:
                        print(f"Player {state.turn} picked {draw}, picks up.")
                    if draw.number == 10:
                        print(f"Bomb! Player {state.turn} goes again.")
                    elif draw.number == 2:
                        print(f"Reset! Player {state.turn} goes again.")
                    elif four_in_a_row:
                        print(f"4 of a kind! Player {state.turn} goes again.")
            else:
                input()
                if len(state.players[state.turn].hand) == 0 and len(state.players[state.turn].face_up) == 0:
                    if can_play(state,pick):
                        print(f"Player {state.turn} plays {pick.cards[0]}, success!")
                    else:
                        print(f"Player {state.turn} plays {pick.cards[0]}, picks up.")
                else:
                    card, face_down_success, four_in_a_row = play(state,pick)
                display(state)
                if pick.cards[-1].number == 10:
                    print(f"Bomb! Player {state.turn} goes again.")
                elif pick.cards[-1].number == 2:
                    print(f"Reset! Player {state.turn} goes again.")
                elif four_in_a_row:
                    print(f"4 of a kind! Player {state.turn} goes again.")
    print(f"Player {state.winner} wins!")

game(2)