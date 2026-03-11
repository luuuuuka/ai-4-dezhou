import { useState, useCallback } from 'react';
import type { GameState, PlayerAction } from '../types/game';
import { createGame, performAction, startNewRound } from '../api/gameApi';
import PlayerSeat from './PlayerSeat';
import CommunityCards from './CommunityCards';
import ActionPanel from './ActionPanel';

export default function GameBoard() {
  const [gameState, setGameState] = useState<GameState | null>(null);
  const [loading, setLoading] = useState(false);
  const [playerName, setPlayerName] = useState('Player');
  const [numOpponents, setNumOpponents] = useState(3);

  const handleNewGame = useCallback(async () => {
    setLoading(true);
    try {
      const state = await createGame(playerName, numOpponents);
      setGameState(state);
    } catch (err) {
      console.error('Failed to create game:', err);
    } finally {
      setLoading(false);
    }
  }, [playerName, numOpponents]);

  const handleAction = useCallback(
    async (action: PlayerAction, amount?: number) => {
      if (!gameState) return;
      setLoading(true);
      try {
        const state = await performAction(gameState.game_id, action, amount);
        setGameState(state);
      } catch (err) {
        console.error('Failed to perform action:', err);
      } finally {
        setLoading(false);
      }
    },
    [gameState]
  );

  const handleNewRound = useCallback(async () => {
    if (!gameState) return;
    setLoading(true);
    try {
      const state = await startNewRound(gameState.game_id);
      setGameState(state);
    } catch (err) {
      console.error('Failed to start new round:', err);
    } finally {
      setLoading(false);
    }
  }, [gameState]);

  // Landing screen
  if (!gameState) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="bg-white rounded-2xl shadow-lg p-8 max-w-md w-full mx-4">
          <h1 className="text-2xl font-bold text-gray-800 text-center mb-6">
            Texas Hold'em Poker
          </h1>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                Your Name
              </label>
              <input
                type="text"
                value={playerName}
                onChange={(e) => setPlayerName(e.target.value)}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-300 text-gray-800"
                placeholder="Enter your name"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                Number of Opponents
              </label>
              <select
                value={numOpponents}
                onChange={(e) => setNumOpponents(parseInt(e.target.value))}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-300 text-gray-800"
              >
                {[1, 2, 3, 4, 5].map((n) => (
                  <option key={n} value={n}>
                    {n} opponent{n > 1 ? 's' : ''}
                  </option>
                ))}
              </select>
            </div>

            <button
              onClick={handleNewGame}
              disabled={loading}
              className="w-full py-3 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-lg transition-colors disabled:opacity-50"
            >
              {loading ? 'Starting...' : 'Start Game'}
            </button>
          </div>
        </div>
      </div>
    );
  }

  const isShowdown = gameState.phase === 'showdown';
  const isFinished = gameState.phase === 'finished';
  const currentPlayer = gameState.players[gameState.current_player_index];
  const isPlayerTurn = currentPlayer?.is_human && !isShowdown && !isFinished;

  // Separate human player from opponents
  const humanPlayerIndex = gameState.players.findIndex((p) => p.is_human);
  const humanPlayer = gameState.players[humanPlayerIndex];
  const opponents = gameState.players.filter((_, i) => i !== humanPlayerIndex);

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-100 px-4 py-3">
        <div className="max-w-5xl mx-auto flex items-center justify-between">
          <h1 className="text-lg font-bold text-gray-800">Texas Hold'em</h1>
          <div className="flex items-center gap-4 text-sm text-gray-500">
            <span>Round {gameState.round_number}</span>
            <span className="font-medium text-amber-600">
              Pot: {gameState.pot}
            </span>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-5xl mx-auto w-full px-4 py-6 flex flex-col gap-6">
        {/* Message */}
        {gameState.message && (
          <div className="text-center">
            <span
              className={`inline-block px-4 py-2 rounded-full text-sm font-medium ${
                gameState.winner
                  ? 'bg-emerald-50 text-emerald-700'
                  : 'bg-gray-100 text-gray-600'
              }`}
            >
              {gameState.message}
            </span>
          </div>
        )}

        {/* Opponents row */}
        <div className="flex justify-center gap-3 flex-wrap">
          {opponents.map((player) => {
            const originalIndex = gameState.players.findIndex(
              (p) => p.name === player.name
            );
            return (
              <PlayerSeat
                key={player.name}
                player={player}
                isCurrentTurn={originalIndex === gameState.current_player_index}
                isDealer={originalIndex === gameState.dealer_index}
                showCards={isShowdown}
              />
            );
          })}
        </div>

        {/* Table / Community Cards */}
        <div className="flex justify-center">
          <div className="bg-emerald-800 rounded-3xl px-8 py-6 shadow-inner">
            <CommunityCards
              cards={gameState.community_cards}
              phase={gameState.phase}
            />
            <div className="text-center mt-3">
              <span className="text-emerald-200 text-sm font-medium">
                Pot: {gameState.pot}
              </span>
            </div>
          </div>
        </div>

        {/* Human player */}
        {humanPlayer && (
          <div className="flex justify-center">
            <PlayerSeat
              player={humanPlayer}
              isCurrentTurn={humanPlayerIndex === gameState.current_player_index}
              isDealer={humanPlayerIndex === gameState.dealer_index}
              showCards={true}
            />
          </div>
        )}

        {/* Actions */}
        {isPlayerTurn && (
          <ActionPanel
            gameState={gameState}
            onAction={handleAction}
            disabled={loading}
          />
        )}

        {/* Showdown / New Round */}
        {(isShowdown || isFinished) && (
          <div className="flex justify-center gap-3">
            {isShowdown && (
              <button
                onClick={handleNewRound}
                disabled={loading}
                className="px-6 py-3 bg-emerald-600 hover:bg-emerald-700 text-white font-semibold rounded-lg transition-colors disabled:opacity-50"
              >
                {loading ? 'Starting...' : 'Next Round'}
              </button>
            )}
            <button
              onClick={() => setGameState(null)}
              className="px-6 py-3 bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium rounded-lg transition-colors"
            >
              New Game
            </button>
          </div>
        )}
      </main>
    </div>
  );
}
