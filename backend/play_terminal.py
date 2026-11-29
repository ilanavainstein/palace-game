from cards import Card, Deck
from game import Player, State, legal_moves

def ask_for_cards(count):
    while True:
        try:
            string = input("select a card/cards (separated by a space) ")
            if string == "q":
                return None
            cards = [int(card) for card in string.split()]
        except ValueError:
            print("please type number(s) separated by a space")
            continue
        if len(cards) == 0:
            print("please pick a card")
            continue
        if len({num for num in cards}) != len(cards):
            print("don't repeat numbers")
            continue
        out_of_range = [num for num in cards if num < 1 or num > count]
        if len(out_of_range) > 0:
            for num in out_of_range:
                print(f"{num} not an option")
            continue
        cards = [n-1 for n in cards]
        return cards

cards = ask_for_cards(4)
print(cards)