import type { Card } from '../types/game';

const suitSymbols: Record<string, string> = {
  hearts: '\u2665',
  diamonds: '\u2666',
  clubs: '\u2663',
  spades: '\u2660',
};

const suitColors: Record<string, string> = {
  hearts: 'text-red-600',
  diamonds: 'text-red-600',
  clubs: 'text-gray-800',
  spades: 'text-gray-800',
};

interface PlayingCardProps {
  card?: Card;
  faceDown?: boolean;
  size?: 'sm' | 'md' | 'lg';
}

export default function PlayingCard({ card, faceDown = false, size = 'md' }: PlayingCardProps) {
  const sizeClasses = {
    sm: 'w-12 h-17 text-xs',
    md: 'w-16 h-22 text-sm',
    lg: 'w-20 h-28 text-base',
  };

  if (faceDown || !card) {
    return (
      <div
        className={`${sizeClasses[size]} rounded-lg border-2 border-gray-300 bg-gradient-to-br from-blue-700 to-blue-900 shadow-md flex items-center justify-center`}
      >
        <div className="text-white text-xl font-bold opacity-50">?</div>
      </div>
    );
  }

  const symbol = suitSymbols[card.suit];
  const colorClass = suitColors[card.suit];

  return (
    <div
      className={`${sizeClasses[size]} rounded-lg border-2 border-gray-200 bg-white shadow-md flex flex-col items-center justify-between p-1 select-none`}
    >
      <div className={`self-start font-bold ${colorClass}`}>
        <div className="leading-tight">{card.rank}</div>
        <div className="leading-tight">{symbol}</div>
      </div>
      <div className={`text-2xl ${colorClass}`}>{symbol}</div>
      <div className={`self-end font-bold ${colorClass} rotate-180`}>
        <div className="leading-tight">{card.rank}</div>
        <div className="leading-tight">{symbol}</div>
      </div>
    </div>
  );
}
