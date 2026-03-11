export interface Card {
  suit: 'hearts' | 'diamonds' | 'clubs' | 'spades';
  rank: string;
}

export interface Player {
  name: string;
  chips: number;
  hand: Card[];
  is_active: boolean;
  is_all_in: boolean;
  current_bet: number;
  is_human: boolean;
  has_acted: boolean;
}

export interface GameState {
  game_id: string;
  players: Player[];
  community_cards: Card[];
  pot: number;
  current_player_index: number;
  phase: string;
  small_blind: number;
  big_blind: number;
  dealer_index: number;
  current_bet: number;
  winner: string | null;
  winner_hand: string | null;
  message: string;
  round_number: number;
}

export type PlayerAction = 'fold' | 'check' | 'call' | 'raise' | 'all_in';
