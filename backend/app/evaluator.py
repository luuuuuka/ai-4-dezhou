from collections import Counter
from itertools import combinations

from app.models import Card, HandRank, RANK_VALUES, Rank


def get_rank_value(rank: Rank) -> int:
    return RANK_VALUES[rank]


def evaluate_hand(cards: list[Card]) -> tuple[HandRank, list[int]]:
    """
    Evaluate the best 5-card poker hand from the given cards.
    Returns (HandRank, tiebreaker_values) where tiebreaker_values
    is used to compare hands of the same rank.
    """
    if len(cards) < 5:
        return HandRank.HIGH_CARD, sorted([c.value() for c in cards], reverse=True)

    best_rank = HandRank.HIGH_CARD
    best_tiebreaker: list[int] = []

    for combo in combinations(cards, 5):
        hand_rank, tiebreaker = _evaluate_five(list(combo))
        if hand_rank.value > best_rank.value or (
            hand_rank.value == best_rank.value and tiebreaker > best_tiebreaker
        ):
            best_rank = hand_rank
            best_tiebreaker = tiebreaker

    return best_rank, best_tiebreaker


def _evaluate_five(cards: list[Card]) -> tuple[HandRank, list[int]]:
    """Evaluate exactly 5 cards."""
    values = sorted([c.value() for c in cards], reverse=True)
    suits = [c.suit for c in cards]
    rank_counts = Counter(values)

    is_flush = len(set(suits)) == 1
    is_straight, straight_high = _check_straight(values)

    # Royal Flush
    if is_flush and is_straight and straight_high == 14:
        return HandRank.ROYAL_FLUSH, [14]

    # Straight Flush
    if is_flush and is_straight:
        return HandRank.STRAIGHT_FLUSH, [straight_high]

    # Four of a Kind
    fours = [v for v, c in rank_counts.items() if c == 4]
    if fours:
        kicker = [v for v in values if v != fours[0]]
        return HandRank.FOUR_OF_A_KIND, fours + sorted(kicker, reverse=True)

    # Full House
    threes = [v for v, c in rank_counts.items() if c == 3]
    pairs = [v for v, c in rank_counts.items() if c == 2]
    if threes and pairs:
        return HandRank.FULL_HOUSE, [threes[0], pairs[0]]

    # Flush
    if is_flush:
        return HandRank.FLUSH, values

    # Straight
    if is_straight:
        return HandRank.STRAIGHT, [straight_high]

    # Three of a Kind
    if threes:
        kickers = sorted([v for v in values if v != threes[0]], reverse=True)
        return HandRank.THREE_OF_A_KIND, threes + kickers

    # Two Pair
    if len(pairs) == 2:
        pairs_sorted = sorted(pairs, reverse=True)
        kicker = [v for v in values if v not in pairs]
        return HandRank.TWO_PAIR, pairs_sorted + kicker

    # One Pair
    if len(pairs) == 1:
        kickers = sorted([v for v in values if v != pairs[0]], reverse=True)
        return HandRank.ONE_PAIR, pairs + kickers

    # High Card
    return HandRank.HIGH_CARD, values


def _check_straight(values: list[int]) -> tuple[bool, int]:
    """Check if sorted values form a straight. Returns (is_straight, high_card)."""
    unique = sorted(set(values), reverse=True)
    if len(unique) < 5:
        return False, 0

    # Normal straight check
    if unique[0] - unique[4] == 4:
        return True, unique[0]

    # Ace-low straight (A-2-3-4-5)
    if set(unique) == {14, 2, 3, 4, 5}:
        return True, 5

    return False, 0


def hand_rank_name(hand_rank: HandRank) -> str:
    names = {
        HandRank.HIGH_CARD: "High Card",
        HandRank.ONE_PAIR: "One Pair",
        HandRank.TWO_PAIR: "Two Pair",
        HandRank.THREE_OF_A_KIND: "Three of a Kind",
        HandRank.STRAIGHT: "Straight",
        HandRank.FLUSH: "Flush",
        HandRank.FULL_HOUSE: "Full House",
        HandRank.FOUR_OF_A_KIND: "Four of a Kind",
        HandRank.STRAIGHT_FLUSH: "Straight Flush",
        HandRank.ROYAL_FLUSH: "Royal Flush",
    }
    return names.get(hand_rank, "Unknown")
