from enum import Enum
from typing import Optional
from pydantic import BaseModel


class Suit(str, Enum):
    HEARTS = "hearts"
    DIAMONDS = "diamonds"
    CLUBS = "clubs"
    SPADES = "spades"


class Rank(str, Enum):
    TWO = "2"
    THREE = "3"
    FOUR = "4"
    FIVE = "5"
    SIX = "6"
    SEVEN = "7"
    EIGHT = "8"
    NINE = "9"
    TEN = "10"
    JACK = "J"
    QUEEN = "Q"
    KING = "K"
    ACE = "A"


RANK_VALUES = {
    Rank.TWO: 2,
    Rank.THREE: 3,
    Rank.FOUR: 4,
    Rank.FIVE: 5,
    Rank.SIX: 6,
    Rank.SEVEN: 7,
    Rank.EIGHT: 8,
    Rank.NINE: 9,
    Rank.TEN: 10,
    Rank.JACK: 11,
    Rank.QUEEN: 12,
    Rank.KING: 13,
    Rank.ACE: 14,
}


class Card(BaseModel):
    suit: Suit
    rank: Rank

    def value(self) -> int:
        return RANK_VALUES[self.rank]

    def __hash__(self) -> int:
        return hash((self.suit, self.rank))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Card):
            return False
        return self.suit == other.suit and self.rank == other.rank


class HandRank(int, Enum):
    HIGH_CARD = 1
    ONE_PAIR = 2
    TWO_PAIR = 3
    THREE_OF_A_KIND = 4
    STRAIGHT = 5
    FLUSH = 6
    FULL_HOUSE = 7
    FOUR_OF_A_KIND = 8
    STRAIGHT_FLUSH = 9
    ROYAL_FLUSH = 10


class GamePhase(str, Enum):
    WAITING = "waiting"
    PRE_FLOP = "pre_flop"
    FLOP = "flop"
    TURN = "turn"
    RIVER = "river"
    SHOWDOWN = "showdown"
    FINISHED = "finished"


class PlayerAction(str, Enum):
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    RAISE = "raise"
    ALL_IN = "all_in"


class ActionRequest(BaseModel):
    action: PlayerAction
    amount: Optional[int] = None


class Player(BaseModel):
    name: str
    chips: int = 1000
    hand: list[Card] = []
    is_active: bool = True
    is_all_in: bool = False
    current_bet: int = 0
    is_human: bool = False
    has_acted: bool = False

    class Config:
        arbitrary_types_allowed = True


class GameState(BaseModel):
    game_id: str
    players: list[Player]
    community_cards: list[Card] = []
    pot: int = 0
    current_player_index: int = 0
    phase: GamePhase = GamePhase.WAITING
    small_blind: int = 10
    big_blind: int = 20
    dealer_index: int = 0
    current_bet: int = 0
    winner: Optional[str] = None
    winner_hand: Optional[str] = None
    message: str = ""
    round_number: int = 1

    class Config:
        arbitrary_types_allowed = True
