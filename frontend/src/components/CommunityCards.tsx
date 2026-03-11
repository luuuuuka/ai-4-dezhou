import type { Card } from '../types/game';
import PlayingCard from './PlayingCard';

interface CommunityCardsProps {
  cards: Card[];
  phase: string;
}

export default function CommunityCards({ cards, phase }: CommunityCardsProps) {
  const placeholders = 5 - cards.length;

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="text-xs text-gray-400 uppercase tracking-wider font-medium">
        {phase === 'pre_flop'
          ? 'Pre-Flop'
          : phase === 'flop'
          ? 'Flop'
          : phase === 'turn'
          ? 'Turn'
          : phase === 'river'
          ? 'River'
          : phase === 'showdown'
          ? 'Showdown'
          : phase}
      </div>
      <div className="flex gap-2">
        {cards.map((card, i) => (
          <PlayingCard key={i} card={card} size="md" />
        ))}
        {Array.from({ length: placeholders }).map((_, i) => (
          <div
            key={`placeholder-${i}`}
            className="w-16 h-22 rounded-lg border-2 border-dashed border-gray-200 bg-gray-50"
          />
        ))}
      </div>
    </div>
  );
}
