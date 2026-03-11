import random
import uuid
from typing import Optional

from app.models import (
    Card,
    GamePhase,
    GameState,
    Player,
    PlayerAction,
    Rank,
    Suit,
)
from app.evaluator import evaluate_hand, hand_rank_name


def create_deck() -> list[Card]:
    """Create a standard 52-card deck."""
    deck = []
    for suit in Suit:
        for rank in Rank:
            deck.append(Card(suit=suit, rank=rank))
    random.shuffle(deck)
    return deck


class Game:
    def __init__(self, player_name: str = "Player", num_opponents: int = 3):
        self.game_id = str(uuid.uuid4())
        self.deck: list[Card] = []
        self.state = GameState(
            game_id=self.game_id,
            players=[],
            phase=GamePhase.WAITING,
        )
        self._setup_players(player_name, num_opponents)

    def _setup_players(self, player_name: str, num_opponents: int) -> None:
        players = [
            Player(name=player_name, chips=1000, is_human=True),
        ]
        ai_names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank"]
        for i in range(min(num_opponents, len(ai_names))):
            players.append(Player(name=ai_names[i], chips=1000, is_human=False))
        self.state.players = players

    def start_new_round(self) -> GameState:
        """Start a new round of poker."""
        self.deck = create_deck()
        self.state.community_cards = []
        self.state.pot = 0
        self.state.current_bet = 0
        self.state.winner = None
        self.state.winner_hand = None
        self.state.message = ""

        # Reset players
        for player in self.state.players:
            player.hand = []
            player.current_bet = 0
            player.has_acted = False
            if player.chips > 0:
                player.is_active = True
                player.is_all_in = False
            else:
                player.is_active = False

        # Move dealer
        active_count = sum(1 for p in self.state.players if p.is_active)
        if active_count < 2:
            self.state.phase = GamePhase.FINISHED
            self.state.message = "Not enough players with chips to continue."
            return self.state

        self.state.dealer_index = self._next_active_player(self.state.dealer_index)

        # Post blinds
        sb_index = self._next_active_player(self.state.dealer_index)
        bb_index = self._next_active_player(sb_index)

        self._post_blind(sb_index, self.state.small_blind)
        self._post_blind(bb_index, self.state.big_blind)
        self.state.current_bet = self.state.big_blind

        # Deal hole cards
        for player in self.state.players:
            if player.is_active:
                player.hand = [self.deck.pop(), self.deck.pop()]

        # Set first player to act (after big blind)
        self.state.current_player_index = self._next_active_player(bb_index)
        self.state.phase = GamePhase.PRE_FLOP
        self.state.message = f"Round {self.state.round_number} - Pre-flop"

        # If it's an AI player's turn, process AI actions
        self._process_ai_turns()

        return self.state

    def _post_blind(self, player_index: int, amount: int) -> None:
        player = self.state.players[player_index]
        actual_amount = min(amount, player.chips)
        player.chips -= actual_amount
        player.current_bet = actual_amount
        self.state.pot += actual_amount
        if player.chips == 0:
            player.is_all_in = True

    def _next_active_player(self, current_index: int) -> int:
        """Find the next active player after current_index."""
        num_players = len(self.state.players)
        next_idx = (current_index + 1) % num_players
        while next_idx != current_index:
            player = self.state.players[next_idx]
            if player.is_active and not player.is_all_in:
                return next_idx
            next_idx = (next_idx + 1) % num_players
        return current_index

    def perform_action(self, action: PlayerAction, amount: Optional[int] = None) -> GameState:
        """Perform a player action."""
        if self.state.phase in (GamePhase.FINISHED, GamePhase.SHOWDOWN, GamePhase.WAITING):
            return self.state

        player = self.state.players[self.state.current_player_index]

        if not player.is_human:
            return self.state

        self._execute_action(player, action, amount)
        self._advance_game()

        return self.state

    def _execute_action(self, player: Player, action: PlayerAction, amount: Optional[int] = None) -> None:
        if action == PlayerAction.FOLD:
            player.is_active = False
            player.has_acted = True
            self.state.message = f"{player.name} folds."

        elif action == PlayerAction.CHECK:
            if player.current_bet < self.state.current_bet:
                # Can't check, must at least call
                self.state.message = f"{player.name} cannot check. Must call or fold."
                return
            player.has_acted = True
            self.state.message = f"{player.name} checks."

        elif action == PlayerAction.CALL:
            call_amount = self.state.current_bet - player.current_bet
            actual_amount = min(call_amount, player.chips)
            player.chips -= actual_amount
            player.current_bet += actual_amount
            self.state.pot += actual_amount
            player.has_acted = True
            if player.chips == 0:
                player.is_all_in = True
            self.state.message = f"{player.name} calls {actual_amount}."

        elif action == PlayerAction.RAISE:
            raise_amount = amount if amount else self.state.big_blind
            total_bet = self.state.current_bet + raise_amount
            needed = total_bet - player.current_bet
            actual_amount = min(needed, player.chips)
            player.chips -= actual_amount
            player.current_bet += actual_amount
            self.state.pot += actual_amount
            self.state.current_bet = player.current_bet
            player.has_acted = True
            # Reset has_acted for other active players
            for p in self.state.players:
                if p != player and p.is_active and not p.is_all_in:
                    p.has_acted = False
            if player.chips == 0:
                player.is_all_in = True
            self.state.message = f"{player.name} raises to {player.current_bet}."

        elif action == PlayerAction.ALL_IN:
            all_in_amount = player.chips
            player.current_bet += all_in_amount
            self.state.pot += all_in_amount
            player.chips = 0
            player.is_all_in = True
            player.has_acted = True
            if player.current_bet > self.state.current_bet:
                self.state.current_bet = player.current_bet
                for p in self.state.players:
                    if p != player and p.is_active and not p.is_all_in:
                        p.has_acted = False
            self.state.message = f"{player.name} goes all-in with {all_in_amount}!"

    def _advance_game(self) -> None:
        """Advance the game state after an action."""
        # Check if only one player remains
        active_players = [p for p in self.state.players if p.is_active]
        if len(active_players) == 1:
            winner = active_players[0]
            winner.chips += self.state.pot
            self.state.winner = winner.name
            self.state.winner_hand = "Last player standing"
            self.state.phase = GamePhase.SHOWDOWN
            self.state.message = f"{winner.name} wins {self.state.pot} chips!"
            self.state.pot = 0
            self.state.round_number += 1
            return

        # Check if betting round is complete
        active_non_allin = [
            p for p in self.state.players if p.is_active and not p.is_all_in
        ]

        all_acted = all(p.has_acted for p in active_non_allin)
        all_even = all(
            p.current_bet == self.state.current_bet for p in active_non_allin
        )

        if all_acted and all_even:
            self._next_phase()
        else:
            self.state.current_player_index = self._next_active_player(
                self.state.current_player_index
            )
            # Process AI turns
            self._process_ai_turns()

    def _next_phase(self) -> None:
        """Move to the next phase of the game."""
        # Reset betting state
        for player in self.state.players:
            player.current_bet = 0
            player.has_acted = False
        self.state.current_bet = 0

        if self.state.phase == GamePhase.PRE_FLOP:
            # Deal flop (3 cards)
            self.deck.pop()  # Burn
            self.state.community_cards.extend(
                [self.deck.pop() for _ in range(3)]
            )
            self.state.phase = GamePhase.FLOP
            self.state.message = "Flop dealt."

        elif self.state.phase == GamePhase.FLOP:
            # Deal turn (1 card)
            self.deck.pop()  # Burn
            self.state.community_cards.append(self.deck.pop())
            self.state.phase = GamePhase.TURN
            self.state.message = "Turn dealt."

        elif self.state.phase == GamePhase.TURN:
            # Deal river (1 card)
            self.deck.pop()  # Burn
            self.state.community_cards.append(self.deck.pop())
            self.state.phase = GamePhase.RIVER
            self.state.message = "River dealt."

        elif self.state.phase == GamePhase.RIVER:
            self._showdown()
            return

        # Set first active player after dealer
        self.state.current_player_index = self._next_active_player(
            self.state.dealer_index
        )

        # Check if we need to skip to showdown (all players all-in or only 1 can act)
        active_non_allin = [
            p for p in self.state.players if p.is_active and not p.is_all_in
        ]
        if len(active_non_allin) <= 1:
            # Auto-advance through remaining phases
            if self.state.phase != GamePhase.RIVER:
                for p in self.state.players:
                    p.has_acted = True
                self._next_phase()
            return

        # Process AI turns
        self._process_ai_turns()

    def _showdown(self) -> None:
        """Determine the winner at showdown."""
        self.state.phase = GamePhase.SHOWDOWN
        active_players = [p for p in self.state.players if p.is_active]

        best_player: Optional[Player] = None
        best_rank = None
        best_tiebreaker: list[int] = []

        for player in active_players:
            all_cards = player.hand + self.state.community_cards
            hand_rank, tiebreaker = evaluate_hand(all_cards)

            if best_rank is None or hand_rank.value > best_rank.value or (
                hand_rank.value == best_rank.value and tiebreaker > best_tiebreaker
            ):
                best_player = player
                best_rank = hand_rank
                best_tiebreaker = tiebreaker

        if best_player and best_rank:
            best_player.chips += self.state.pot
            self.state.winner = best_player.name
            self.state.winner_hand = hand_rank_name(best_rank)
            self.state.message = (
                f"{best_player.name} wins {self.state.pot} chips with {hand_rank_name(best_rank)}!"
            )
            self.state.pot = 0
        self.state.round_number += 1

    def _process_ai_turns(self) -> None:
        """Process AI player turns automatically."""
        max_iterations = len(self.state.players) * 2  # Safety limit
        iterations = 0

        while iterations < max_iterations:
            if self.state.phase in (GamePhase.FINISHED, GamePhase.SHOWDOWN):
                break

            current_player = self.state.players[self.state.current_player_index]

            if current_player.is_human:
                break

            if not current_player.is_active or current_player.is_all_in:
                self.state.current_player_index = self._next_active_player(
                    self.state.current_player_index
                )
                iterations += 1
                continue

            # AI decision
            action = self._ai_decide(current_player)
            self._execute_action(current_player, action)
            self._advance_game()
            iterations += 1

    def _ai_decide(self, player: Player) -> PlayerAction:
        """Simple AI decision making."""
        call_amount = self.state.current_bet - player.current_bet

        if call_amount == 0:
            # Can check or raise
            r = random.random()
            if r < 0.6:
                return PlayerAction.CHECK
            elif r < 0.85:
                return PlayerAction.RAISE
            else:
                return PlayerAction.CHECK
        else:
            # Must call, raise, or fold
            pot_odds = call_amount / (self.state.pot + call_amount) if (self.state.pot + call_amount) > 0 else 1

            if call_amount > player.chips * 0.5:
                # Large bet relative to stack
                r = random.random()
                if r < 0.4:
                    return PlayerAction.FOLD
                elif r < 0.8:
                    return PlayerAction.CALL
                else:
                    return PlayerAction.ALL_IN
            elif pot_odds > 0.4:
                r = random.random()
                if r < 0.3:
                    return PlayerAction.FOLD
                else:
                    return PlayerAction.CALL
            else:
                r = random.random()
                if r < 0.1:
                    return PlayerAction.FOLD
                elif r < 0.7:
                    return PlayerAction.CALL
                else:
                    return PlayerAction.RAISE

    def get_state_for_player(self) -> dict:
        """Get game state formatted for the human player (hide opponent hands)."""
        state_dict = self.state.model_dump()

        for i, player in enumerate(state_dict["players"]):
            if not self.state.players[i].is_human:
                if self.state.phase != GamePhase.SHOWDOWN:
                    player["hand"] = []

        return state_dict


# In-memory game store
games: dict[str, Game] = {}


def create_game(player_name: str = "Player", num_opponents: int = 3) -> Game:
    game = Game(player_name=player_name, num_opponents=num_opponents)
    games[game.game_id] = game
    return game


def get_game(game_id: str) -> Optional[Game]:
    return games.get(game_id)
