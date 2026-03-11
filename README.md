# Texas Hold'em Poker

A web-based Texas Hold'em poker game with React frontend and Python FastAPI backend.

## Project Structure

```
├── backend/          # FastAPI backend
│   ├── app/
│   │   ├── main.py       # API endpoints
│   │   ├── game.py       # Game engine & state management
│   │   ├── evaluator.py  # Poker hand evaluator
│   │   └── models.py     # Data models
│   └── requirements.txt
├── frontend/         # React + TypeScript + Vite frontend
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── api/          # API client
│   │   └── types/        # TypeScript types
│   └── package.json
```

## Features

- Play Texas Hold'em against AI opponents (1-5)
- Full game flow: pre-flop, flop, turn, river, showdown
- Player actions: fold, check, call, raise, all-in
- Poker hand evaluation (high card through royal flush)
- Clean, minimal UI design
- Responsive layout

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend dev server runs at http://localhost:5173 and proxies API requests to the backend at http://localhost:8000.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/game/new` | Create a new game |
| GET | `/api/game/{game_id}` | Get game state |
| POST | `/api/game/{game_id}/action` | Perform player action |
| POST | `/api/game/{game_id}/new-round` | Start next round |
