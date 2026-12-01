import random

class Card:
    def __init__(self, number, suit):
        self.number = number
        self.suit = suit

    def __str__(self):
        numbers = {2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7", 8: "8", 9: "9", 10: "10", 11: "Jack", 12: "Queen", 13: "King", 14: "Ace"}
        suits = {"spades": "♠","clubs": "♣","hearts":"♥","diamonds":"♦"}
        return f"{numbers[self.number]} of {self.suit}"

    def __eq__(self, card):
        return self.number == card.number and self.suit == card.suit

class Deck:
    def __init__(self, cards=None):
        if cards is None:
            cards = []
        self.cards = cards

    def shuffle(self):
        random.shuffle(self.cards)
        
    def draw(self,card=None):
        if len(self.cards) == 0:
            raise ValueError("deck is empty")
        if card is None:
            card = self.cards.pop()
        else:
            if isinstance(card,Card):
                if card not in self.cards:
                    raise ValueError(f"{card} not in deck")
                self.cards.remove(card)
            elif isinstance(card,Deck):
                for i in card.cards:
                    self.draw(i)
        
        return card


    def add(self, card):
        if len(self) == 0: top = 0
        else: top = self.cards[-1].number
        if isinstance(card, Card):
            self.cards.append(card)
        elif isinstance(card, Deck):
            for i in card.cards:
                self.cards.append(i)
        

    def reset_full(self):
        for num in range(2,15):
            for suit in ["spades", "clubs", "hearts", "diamonds"]:
                self.add(Card(num, suit))

    def deal(self, num_players, count):
        decks = []
        for j in range(num_players):
            decks.append(Deck())
        for i in range(count):
            for j in range(num_players):
                decks[j].add(self.draw())
        return decks

    def __str__(self):
        card_list = []
        for i in self.cards:
            card_list.append(str(i))
        return "\n".join(card_list)

    def __len__(self):
        return len(self.cards)

    @property
    def value(self):
        value = 0
        for card in reversed(self.cards):
            if card.number != 9:
                if card.number not in (2,10):
                    value = card.number
                break
        return value

    @property
    def repeats(self):
        if len(self) == 0:
            return 0
        effective = []
        prev = 0
        for card in self.cards:
            if card.number == 9:
                effective.append(prev)
            else:
                effective.append(card.number)
                prev = card.number

        repeats = 0
        top = effective[-1]
        for card in reversed(effective):
            if card == top:
                repeats += 1
            else:
                break  
        return repeats

    def __eq__(self, other): # checks of two Decks with unique cards have the same cards
        if len(self) != len(other):
            return False
        for card in self.cards:
            if card not in other.cards:
                return False
        return True
