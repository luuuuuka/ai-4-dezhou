import type { Player } from '../types/game';
import PlayingCard from './PlayingCard';

interface PlayerSeatProps {
  player: Player;
  isCurrentTurn: boolean;
  isDealer: boolean;
  showCards: boolean;
}

export default function PlayerSeat({
  player,
  isCurrentTurn,
  isDealer,
  showCards,
}: PlayerSeatProps) {
  const isActive = player.is_active;
  const borderColor = isCurrentTurn
    ? 'border-amber-400 shadow-lg shadow-amber-100'
    : isActive
    ? 'border-gray-200'
    : 'border-gray-100 opacity-60';

  return (
    <div
      className={`relative flex flex-col items-center gap-1 p-3 rounded-xl border-2 ${borderColor} bg-white transition-all duration-300`}
    >
      {/* Dealer chip */}
      {isDealer && (
        <div className="absolute -top-2 -right-2 w-6 h-6 rounded-full bg-yellow-400 text-xs font-bold flex items-center justify-center text-yellow-900 shadow">
          D
        </div>
      )}

      {/* Player name and chips */}
      <div className="text-center">
        <div className="font-semibold text-gray-800 text-sm">
          {player.name}
          {player.is_human && (
            <span className="ml-1 text-xs text-blue-500">(You)</span>
          )}
        </div>
        <div className="text-xs text-gray-500">{player.chips} chips</div>
      </div>

      {/* Cards */}
      <div className="flex gap-1 mt-1">
        {player.hand.length > 0 ? (
          player.hand.map((card, i) => (
            <PlayingCard
              key={i}
              card={showCards || player.is_human ? card : undefined}
              faceDown={!showCards && !player.is_human}
              size="sm"
            />
          ))
        ) : isActive ? (
          <>
            <PlayingCard faceDown size="sm" />
            <PlayingCard faceDown size="sm" />
          </>
        ) : null}
      </div>

      {/* Current bet */}
      {player.current_bet > 0 && (
        <div className="text-xs font-medium text-amber-600 mt-1">
          Bet: {player.current_bet}
        </div>
      )}

      {/* Status badges */}
      {!isActive && (
        <span className="text-xs text-gray-400 italic">Folded</span>
      )}
      {player.is_all_in && (
        <span className="text-xs font-bold text-red-500">ALL IN</span>
      )}
    </div>
  );
}
