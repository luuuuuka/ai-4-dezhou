import { useState } from 'react';
import type { GameState, PlayerAction } from '../types/game';

interface ActionPanelProps {
  gameState: GameState;
  onAction: (action: PlayerAction, amount?: number) => void;
  disabled: boolean;
}

export default function ActionPanel({ gameState, onAction, disabled }: ActionPanelProps) {
  const [raiseAmount, setRaiseAmount] = useState(gameState.big_blind);

  const currentPlayer = gameState.players[gameState.current_player_index];
  if (!currentPlayer || !currentPlayer.is_human) return null;

  const callAmount = gameState.current_bet - currentPlayer.current_bet;
  const canCheck = callAmount === 0;
  const minRaise = gameState.big_blind;
  const maxRaise = currentPlayer.chips;

  return (
    <div className="flex flex-col items-center gap-3 p-4 bg-white rounded-xl border border-gray-200 shadow-sm">
      <div className="text-sm text-gray-600 font-medium">Your Turn</div>

      <div className="flex gap-2 flex-wrap justify-center">
        {/* Fold */}
        <button
          onClick={() => onAction('fold')}
          disabled={disabled}
          className="px-4 py-2 rounded-lg bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Fold
        </button>

        {/* Check / Call */}
        {canCheck ? (
          <button
            onClick={() => onAction('check')}
            disabled={disabled}
            className="px-4 py-2 rounded-lg bg-green-50 hover:bg-green-100 text-green-700 font-medium text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Check
          </button>
        ) : (
          <button
            onClick={() => onAction('call')}
            disabled={disabled}
            className="px-4 py-2 rounded-lg bg-green-50 hover:bg-green-100 text-green-700 font-medium text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Call {callAmount}
          </button>
        )}

        {/* Raise */}
        <div className="flex items-center gap-1">
          <button
            onClick={() => onAction('raise', raiseAmount)}
            disabled={disabled || currentPlayer.chips <= 0}
            className="px-4 py-2 rounded-lg bg-amber-50 hover:bg-amber-100 text-amber-700 font-medium text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Raise
          </button>
          <input
            type="number"
            value={raiseAmount}
            onChange={(e) => {
              const val = parseInt(e.target.value) || minRaise;
              setRaiseAmount(Math.min(Math.max(val, minRaise), maxRaise));
            }}
            min={minRaise}
            max={maxRaise}
            className="w-20 px-2 py-2 border border-gray-200 rounded-lg text-sm text-center focus:outline-none focus:ring-2 focus:ring-amber-300"
          />
        </div>

        {/* All In */}
        <button
          onClick={() => onAction('all_in')}
          disabled={disabled || currentPlayer.chips <= 0}
          className="px-4 py-2 rounded-lg bg-red-50 hover:bg-red-100 text-red-600 font-medium text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          All In ({currentPlayer.chips})
        </button>
      </div>
    </div>
  );
}
