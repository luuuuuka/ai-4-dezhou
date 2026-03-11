import type { GameState, PlayerAction } from '../types/game';

const API_BASE = '/api';

export async function createGame(
  playerName: string = 'Player',
  numOpponents: number = 3
): Promise<GameState> {
  const response = await fetch(`${API_BASE}/game/new`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      player_name: playerName,
      num_opponents: numOpponents,
    }),
  });
  if (!response.ok) throw new Error('Failed to create game');
  return response.json();
}

export async function getGameState(gameId: string): Promise<GameState> {
  const response = await fetch(`${API_BASE}/game/${gameId}`);
  if (!response.ok) throw new Error('Failed to get game state');
  return response.json();
}

export async function performAction(
  gameId: string,
  action: PlayerAction,
  amount?: number
): Promise<GameState> {
  const response = await fetch(`${API_BASE}/game/${gameId}/action`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ action, amount }),
  });
  if (!response.ok) throw new Error('Failed to perform action');
  return response.json();
}

export async function startNewRound(gameId: string): Promise<GameState> {
  const response = await fetch(`${API_BASE}/game/${gameId}/new-round`, {
    method: 'POST',
  });
  if (!response.ok) throw new Error('Failed to start new round');
  return response.json();
}
