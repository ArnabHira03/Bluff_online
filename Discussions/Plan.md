# Bluff: Build Plan

## Context
Bluff is a browser card game for a private group of friends. The server runs on the owner's Fedora laptop. Players join from phone browsers on the same Wi‑Fi or on other networks through a Cloudflare quick tunnel. The server owns all game state.

Sources of truth:
- Rules: `Discussions/House_rules.md`
- Terms: `Discussions/Glossary.md`
- Every decision: `Discussions/grilling_session.md`

This first build checks playability. The UI is a plain, functional mobile layout; visual design comes in a later session.

## Stack
| Part | Choice |
|---|---|
| Backend | Python 3.11 + FastAPI |
| ASGI server | Uvicorn |
| Communication | REST + native WebSockets |
| Live game state | In-memory Python objects |
| Persistence | SQLite (stdlib `sqlite3`) |
| Frontend | React + TypeScript (Vite) + Tailwind CSS |
| Tests | pytest + HTTPX, FastAPI WebSocket test client |
| Remote access | `cloudflared` quick tunnel (already installed) |

## Project layout
```
src/bluff/
  engine/        cards, deck building, match state machine, actions, events, stats counters
  server/        FastAPI app, REST routes, WebSocket handler, room manager, snapshots, timers, db
  __init__.py    main() starts uvicorn
web/             Vite + React + TypeScript + Tailwind app, with shared types for WebSocket messages and snapshots
tests/           engine, REST and WebSocket tests
scripts/start.sh builds web/, starts the server and quick tunnel, prints the URL
```
The existing `src/bluff/__init__.py` `main()` and the `bluff` script entry in `pyproject.toml` become the server entry point.

## Phase 1: Rules engine
Pure Python with no I/O, so every rule can be unit-tested.

- **Cards**: each card has a unique id, a rank (2–A) or Joker, and a suit. Deck count and jokers follow the player-count table.
- **Deal**: shuffle, deal everything one at a time from a random seat. The first lead is random.
- **Match state**: seats in turn order, hands, round rank, pile as an ordered list of plays (player, card ids), latest play, challenge-right holder, current turn, consecutive passes, finished order, unplaced, leavers.
- **Actions**, each validated and returning events or an error:
  - `call_play(cards, rank)`: lead only, at least one card, rank is not Joker.
  - `play(cards)`: cards must be in the hand.
  - `pass_()`: never allowed for the lead's opening play.
  - `challenge()`: only the challenge-right holder, only against the latest play.
  - `leave()`: cards set aside, player becomes a leaver.
  - `timeout()`: pass, or for a lead one random card called at its true rank.
- **Challenge**: reveal the latest play only. Any card that isn't the round rank or a Joker means the challenge succeeds and the placer takes the pile. Otherwise the challenger takes it. The round always ends.
- **Everyone passes**: the turn returns to the last placer, who may play or pass. If they pass the round ends and the pile is set aside.
- **Last cards**: the player is "pending" until the cards survive. That happens when someone plays on top, when all others pass (the round ends and the pile is set aside), or when a challenge against them fails. If the challenge succeeds they take the pile.
- **Next lead**: the next active player to the left of the previous lead.
- **Match end**: the podium (3 players: 1st; 4: 1st–2nd; 5–12: 1st–3rd) is based on the starting player count. The match also ends if fewer than 2 players still hold cards. Unplaced players are ranked equal. Leavers sit below them, the earliest leaver last.
- **Stats counters per player**: successful challenges, caught bluffing, bluffs got away (a false play that became unchallengeable or was set aside unrevealed).

## Phase 2: Rooms and lobby (REST + WebSocket)
- **REST**
  - `POST /api/rooms {nickname}` → room code, player token. The creator is host.
  - `POST /api/rooms/{code}/join {nickname}` → player token. Rejected if the match has started, the room is full (12), or the nickname is taken (case-insensitive).
  - `GET /api/rooms/{code}` → exists, joinable, player count.
  - `GET /api/leaderboard`, `GET /api/matches`, `GET /api/health`.
- **WebSocket** `/ws/rooms/{code}?token=…`
  - Client → server: `{type, seq, ...}` for `kick`, `settings` (turn timer: off/15/30/60), `start` (3–12 players), `rematch`, `call_play`, `play`, `pass`, `challenge`, `skip_review`, `leave`.
  - Server → client: `snapshot` after every change, built per player (own hand plus public state only). One-off events: `reveal`, `pile_review` (pile taker only), `turn_toast`, `error {seq, message}`.
  - A repeated or stale `seq` is ignored.
- **Room manager**: rooms keyed by code. The host passes to the longest-connected player. Seats are held on disconnect; reconnecting with the same token gets the latest snapshot. A room is deleted when empty or after 30 minutes with nobody connected.

## Phase 3: React game screen (functional, unstyled)
- **Screens**: Home, Lobby, Game, Results, Leaderboard.
- The browser stores the player token per room code in `localStorage` and reconnects automatically.
- **Game screen**:
  - Opponents strip: chips with nickname, count, turn ring, challenge-right marker, disconnected badge, 🏁, last cards marker.
  - Centre pile with the round rank badge and pile count.
  - Claim log sidebar behind a toggle button, cleared each round.
  - Hand as rank stacks (2→A, Jokers last) with count badges. Tapping a stack lifts one card, tapping a lifted card returns it, plus a Clear button.
  - Actions: Call (lead: opens the 13-rank grid, then sends `call_play`), Play, Pass, Challenge (only for the holder, with confirmation), Leave (with confirmation).
  - Turn toast "Your turn now" that fades after 5–8 s. Error toast.
- **Dev**: Vite dev server and Uvicorn run separately, and Vite proxies `/api` and `/ws`.

## Phase 4: Reveal, pile review, timers, reconnects
- **Reveal**: about 3 s for everyone, showing the challenged cards, the verdict and the pile taker.
- **Pile review**: about 10 s for the pile taker only, showing the round's cards in play order with no names. A tap sends `skip_review`. Others see "X is reviewing the pile · Ns". The next round starts after the review ends.
- **Turn timer**: an asyncio task per room, paused during reveal and pile review. On expiry the server applies `timeout()`.
- Reconnect and host-transfer edge cases are tested over WebSocket.

## Phase 5: SQLite stats and leaderboard
- **Tables**
  - `players(id, nickname, nickname_key UNIQUE)`
  - `matches(id, started_at, ended_at, player_count)`
  - `match_players(match_id, player_id, seat, result [placed|unplaced|leaver], placement, avg_finish_value, successful_challenges, caught_bluffing, bluffs_got_away)`
- Results are written when a match ends. An unplaced player's `avg_finish_value` is the place right after the podium.
- **Leaderboard**: matches played, wins, average finish, the three challenge stats.
- **Match history**: recent matches with rankings.

## Phase 6: Startup script and tunnel
- `scripts/start.sh`:
  - builds `web/`
  - starts Uvicorn on `127.0.0.1:8000`, with FastAPI serving the built files
  - starts `cloudflared tunnel --url http://127.0.0.1:8000`
  - parses the `*.trycloudflare.com` URL and prints the app URL and the LAN URL
- The client builds a room's share link from the address it was opened on (`window.location.origin`), so it is automatically the tunnel URL for remote players and the LAN URL on Wi‑Fi.

## Confirmed details
- Leavers are ranked among themselves by leave time. The earliest leaver is last.
- The podium size is set by the starting player count. Leavers do not shrink it. The match also ends if fewer than 2 players still hold cards.
- A bluff got away when a false play can no longer be challenged: someone played on top of it, or the pile was set aside unrevealed.
- The share link is built from `window.location.origin`.
- The your-turn alert is the turn toast only. No vibration or sound.
- The frontend is written in TypeScript.

## Verification
- **Phase 1**: pytest covers every rule in `House_rules.md`. That includes jokers, challenge success and failure, the everyone-passes loop, all three ways last cards survive, finished-lead skipping, podium end for 3, 4 and 5+ players, leavers, timeouts and stats counters.
- **Phase 2**: HTTPX tests for every REST route. WebSocket tests prove a snapshot never contains another player's cards, invalid actions return `error` and leave state unchanged, and a duplicate `seq` is ignored.
- **Phases 3–4**: play a full match in several browser windows, using mobile device emulation, against the dev servers.
- **Phase 6**: run `scripts/start.sh`. Join from one phone on the home Wi‑Fi and one on mobile data, play a match to the end, and check the leaderboard updates.

## Deferred
- Visual design: theme, card faces, animations.
- Spectators, chat, named tunnel with a stable domain, iOS-specific behaviour.
