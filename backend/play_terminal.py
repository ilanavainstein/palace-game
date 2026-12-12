from cards import Card, Deck
from game import legal_moves, new_game, set_face_up, play, pick_up_pile, risk
from bots import bot_choose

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

def print_comment(record):
    if record.cards is not None:
        cards = ", ".join([str(card) for card in record.cards])
    who = "You" if record.player == 0 else f"Player {record.player}"
    go_again = " Go again." if record.player == 0 else f" Player {record.player} goes again."
    pick_up = ""
    pick_up = f"{record.picked_up} cards" if record.picked_up > 1 else f"{record.picked_up} card"
    if record.winner is not None: go_again = ""
    if record.action == "play":
        print(f"{who} played {cards}.")
    elif record.action == "flip" or record.action == "risk":
        if record.success:
            print(f"{who} picked {cards}. Success!")
        else:
            print(f"{who} picked {cards}. Pick up {pick_up}!")
    elif record.action == "pick up":
        print(f"No legal moves. {who} picked up {pick_up}.")
    if record.burned:
        if record.reason_burned == "2":
            print(f"Reset!{go_again}")
        elif record.reason_burned == "10":
            print(f"Bomb!{go_again}")
        elif record.reason_burned == "4":
            print(f"Four of a kind!{go_again}")
    if record.winner is not None:
        if record.winner == 0:
            print("You win!")
        else:
            print(f"Player {record.winner} wins.")

def game(num_players):
    state = new_game(num_players)
    display(state)
    face_up_index = ask("Pick 3 cards from your hand to put face-up: ",len(state.players[0].hand),3)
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
                    while True:
                        pick_index = ask("Pick a card/cards: ",len(state.players[0].playing_deck()))
                        if pick_index is None: return # quit
                        pick = Deck([state.players[0].playing_deck().cards[i] for i in pick_index])
                        if pick not in legal_moves(state):
                            print("Not a legal move")
                            continue
                        else:break
                else:
                    pick = bot_choose(state)
                    input()
                
            else: # playing from face-down
                if state.turn == 0:
                    pick_index = ask("Pick a card: ",len(state.players[0].face_down),1)
                    if pick_index is None: return # quit
                    pick_index = pick_index[0]
                    pick = state.players[0].face_down.cards[pick_index]
                else:
                    pick = bot_choose(state).cards[0]
                    input()

            record = play(state,pick)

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
                    record = pick_up_pile(state)
                elif pick == 1:
                    record = risk(state)
            else:
                record = pick_up_pile(state)
        
        display(state)
        print_comment(record)

game(2)