# Bluff: Coordination Board

Sources of truth: `Discussions/House_rules.md`, `Discussions/Glossary.md`, `Discussions/grilling_session.md`, `Discussions/Plan.md`.
Owner of architecture: main agent. Sub-agents propose interface changes in the log; the main agent decides.

Global rule: no code comments, no docstrings, no inline explanatory notes in any file.

## Plan: Design phase 3 (Results and Leaderboard in the Card Stock world), closed

Branch `design_p3`. Direction contract: `.impeccable/surfaces/web-src-screens-results-tsx.md` (read it first; it is binding). Visual system: `DESIGN.md` (map) and `.impeccable/design-full.md` (full text), the tokens and utilities in `web/src/index.css`, and the shipped Home and Lobby (`web/src/screens/Home.tsx`, `web/src/screens/Lobby.tsx`, `web/src/screens/lobby/*`) as the nearest reference. Craft floor: `/home/Arnab_Hira/.claude/skills/impeccable/reference/craft-floor.md`.

| ID | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| D3-SETUP | This plan, the brief and the interface below | main | done | none |
| D3-RESULTS | Redesign `web/src/screens/Results.tsx` as the finishing hand | sub-agent results | done | D3-SETUP |
| D3-BOARD | Redesign `web/src/screens/LeaderboardView.tsx` (standings + recent matches) and its tests | sub-agent board | done | D3-SETUP |
| D3-INTEGRATE | Build, unit and e2e tests, screenshots, finish review, DESIGN.md | main | done | D3-RESULTS, D3-BOARD |

Out of scope (do not build): Home, Lobby, the Game screen, StatusBanner, ErrorToast, App.tsx, any server change, any new font or colour.

File ownership (Design phase 3):
- results: `web/src/screens/Results.tsx`, new files under `web/src/screens/results/`, and in `web/e2e/support.ts` only the Results assertions (around `reaches Results` / `ranking-row`) if they stop matching, and `web/e2e/match.spec.ts` only the `ranking-row` assertions if they stop matching.
- board: `web/src/screens/LeaderboardView.tsx`, `web/src/screens/Leaderboard.tsx`, `web/src/screens/leaderboardFormat.ts` (+ its test), `web/src/screens/LeaderboardView.test.tsx`, new files under `web/src/screens/leaderboard/`, `web/e2e/leaderboard.spec.ts` (its `row`, `readRanking` and cell reads).
- main: everything else, including `web/src/index.css`, `web/src/game/*`, `web/src/components/*`, `web/src/screens/format.ts`, `DESIGN.md`. Need a shared utility, token or formatter? Ask in the log; do not edit these files.
- Screenshots: render with real data or with a temporary preview entry (for example `web/preview-results.html` + `web/src/preview-results.tsx` feeding fixture props). Delete every temporary file before reporting done. Captures go to `.impeccable/review/` (gitignored).

## Interfaces: Design phase 3

- Props, behaviour, error strings and glossary copy are unchanged: Results `{snapshot, send}`, host sends `{type:'rematch'}`, everyone may send `{type:'leave'}`; non-host waiting line "Waiting for the host to start a rematch."; LeaderboardView `{state, onBack}` with "Loading…", the error message, "No matches played yet", "Back", "Recent matches", and the six stat names from Discussions/Glossary.md (matches played, wins, average finish, successful challenges, caught bluffing, bluffs got away).
- Both screens: root `<main>` carries `bluff-table ground mx-auto flex min-h-dvh max-w-xl flex-col font-sans text-ink`, 12px gutters, as Lobby does. Reuse read-only: `primaryButton`, `secondaryButton`, `quietButton` from `web/src/game/Sheet.tsx`; `CardBack` from `web/src/game/CardFace.tsx`; `index`, `ground`, `tab`, `back-pattern`, `animate-drop` utilities and the colours and shadows from `index.css`. Red only on Rematch and on the 1st place index. Navy for the podium rule, rank cards and focus. Pure white only on card faces.
- Results test hooks: `screen-results` on main; one `data-testid="ranking-row"` per standing, in ranking order in the DOM, each with `data-player-id`, `data-result` (`placed|unplaced|leaver`) and `data-place` (the number, or empty). Each row's text contains the nickname, `placeLabel(standing)` and `resultLabel(standing)` (the result word may be visually hidden on podium cards but must stay in the text). `btn-rematch` (host only), `btn-leave-room`.
- Leaderboard test hooks: `screen-leaderboard`; `leaderboard-empty`; one `data-testid="leaderboard-row"` per entry in API order with `data-nickname`; inside it each value sits in an element with `data-stat` = `rank|nickname|matches_played|wins|average_finish|successful_challenges|caught_bluffing|bluffs_got_away` whose text is exactly the value (`average_finish` via `averageFinishLabel`). `match-row` (+ `data-match-id`) containing the player count label; `match-player` (+ `data-nickname`, `data-result`) whose text contains `matchPlayerLabel(player)`. The Back control stays a button named "Back".

## Messages/log: Design phase 3

- main: plan, brief and interface written; D3-RESULTS and D3-BOARD launched in parallel.
- main (D3-INTEGRATE): tsc, oxlint, vitest green; full e2e 9/10 with match.spec failing while the fix rounds edited Results mid-run; rerun of match.spec + leaderboard.spec on the final code 4/4. Finish review: fix, then ship on all 7 scored fixes. DESIGN.md, design-full.md and design.json merged by the documenter.
- board (D3-BOARD): done. LeaderboardView rebuilt in Card Stock: top bar (grey chevron "Back" button, centred "Leaderboard" h1), Standings panel (ruled rows, navy face-white rank card, nickname, wins as 34px index figure, matches played, full-width second line with the four stat names in full) then Recent matches panel (date, player count, players as mini place cards in a 2-column grid, 3 columns from 480px; 1st index in pip, other places navy, unplaced as a dashed empty slot with dim name, leavers on a tiny card back). Loading, error and empty states drawn as panels with card backs / dashed slots. New files under web/src/screens/leaderboard/ (cards, Panel, Standings, RecentMatches). Hooks per interface: leaderboard-row + data-nickname, data-stat on rank|nickname|matches_played|wins|average_finish|successful_challenges|caught_bluffing|bluffs_got_away, match-row + data-match-id, match-player + data-nickname + data-result, leaderboard-empty. e2e leaderboard.spec.ts now reads data-stat cells and the Results data-result/data-place attributes (depends on D3-RESULTS adding them). tsc, oxlint, vitest green; e2e not run. Captures in .impeccable/review/board-*.png. Leaderboard.tsx and leaderboardFormat.ts unchanged.
- board (D3-BOARD): fix round done. Rank cards: ranks 1-3 are ink on face with rank 1's corner index in pip, navy from rank 4. Singular "1 win" / "1 match played" (other counts keep the glossary names). PlaceCard ordinal suffix now sits on the baseline. Standings rows: dashed inner rule dropped and gaps tightened (about 120px per row at 412, down from about 142); full stat names, no collisions at 360. Recent matches entries drop in staggered 60ms (off under reduced motion). No test hooks changed; one unit test added for the singular labels. tsc, oxlint, vitest (97) green; board-*.png recaptured on port 5197, vite stopped, preview files deleted.
- results (D3-RESULTS): started; building Results.tsx plus web/src/screens/results/ (standings split helper + test, podium cards, set-aside list). Rows keep the place label as the first span and the result word as the last span so leaderboard.spec readRanking keeps working; board may also switch it to data-place/data-result.
- results (D3-RESULTS): done. Results.tsx plus web/src/screens/results/{Podium,SetAside}.tsx and hand.ts (+ hand.test.ts). Podium = face-white 5:7 cards (place index top-left and rotated bottom-right, 1st in pip red, others ink, nickname clamped to 2 lines, (you) under it), staggered animate-drop 140ms in finishing order, standing on a navy rule; set-aside pad below with unplaced lines (mute) and leaver lines (dim with a small tilted CardBack); sticky bottom panel with red Rematch (host) or the waiting line, and secondaryButton Leave. Hooks: ranking-row with data-player-id, data-result, data-place (number or empty), in ranking order, first span = placeLabel text, last span = resultLabel text (sr-only on podium cards); btn-rematch, btn-leave-room. e2e support.ts/match.spec.ts unchanged (still match). tsc, oxlint, vitest green; captures .impeccable/review/results-*.png. No requests for main.
- results (D3-RESULTS): fix round done. Unplaced rows lead with a dashed empty slot (22x30, border-[1.5px] dashed navy/35, as UnplacedCard) with "–" kept sr-only; podium cards are sized by count (1: up to 42%/176px, 2: 42%+36%, 3: 37%+31.5%+31.5%), aligned on the navy rule, 1st larger with shadow-lift, a 6px lift and a slight deal tilt (-1.5/1/2.5deg), larger index and name when fewer than 3; nickname clamp no longer clips its ellipsis (padding inside the clamped box, no text-balance); set-aside rows drop one at a time (60ms). Test hooks unchanged. tsc, oxlint, vitest 97/97 green; recaptured .impeccable/review/results-*.png plus results-host4.png (two placed).

## Plan: Design phase 2 (Home and Lobby in the Card Stock world), closed

Branch `design_p2`. Direction contract: `.impeccable/surfaces/web-src-screens-home-tsx.md` (read it first; it is binding). Visual system: `DESIGN.md` and the tokens and utilities in `web/src/index.css`. Craft floor: `/home/Arnab_Hira/.claude/skills/impeccable/reference/craft-floor.md`.

| ID | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| D2-SETUP | This plan and the interface below | main | done | none |
| D2-HOME | Redesign `web/src/screens/Home.tsx` | sub-agent home | done | D2-SETUP |
| D2-LOBBY | Redesign `web/src/screens/Lobby.tsx`, timer chips, e2e timer helpers | sub-agent lobby | done | D2-SETUP |
| D2-INTEGRATE | Build, unit and e2e tests, screenshots, finish review, DESIGN.md | main | done | D2-HOME, D2-LOBBY |

Out of scope (do not build): Results, Leaderboard, StatusBanner, ErrorToast, App.tsx, the Game screen, any server change, any new font or colour.

File ownership (Design phase 2):
- home: `web/src/screens/Home.tsx`, new files under `web/src/screens/home/`.
- lobby: `web/src/screens/Lobby.tsx`, new files under `web/src/screens/lobby/`, `web/e2e/support.ts` (only `chooseTimer`, `expectHostControls`, `startWithTimer`), `web/e2e/lobby.spec.ts` (only the timer assertions).
- main: everything else, including `web/src/index.css`, `web/src/game/*`, `web/src/components/*`, `DESIGN.md`. Need a shared utility or token? Ask in the log; do not edit these files.

## Interfaces: Design phase 2

- Props, behaviour, error strings and glossary copy of Home and Lobby are unchanged. Every existing data-testid stays on an element with the same role: `screen-home`, `input-nickname`, `btn-create`, `input-code`, `btn-join`, `screen-lobby`, `room-code`, `share-link`, `member` (+ `data-player-id`), `btn-kick` (+ `data-player-id`), `btn-start`, `btn-leave-room`.
- Both screens: root `<main>` carries `bluff-table ground min-h-dvh font-sans text-ink`, a single column capped at `max-w-xl`, 12px gutters, as the Game screen does.
- Reuse, read-only: `primaryButton`, `secondaryButton`, `quietButton` from `web/src/game/Sheet.tsx`; the `index`, `ground`, `tab` utilities and the `stock face ink mute faint pip pip-deep navy navy-deep edge dim` colours and `shadow-card shadow-press shadow-lift` from `index.css`. Red only on Join, Start and urgency; navy for code slots, the minimum rule and focus.
- Room code entry on Home: the input `input-code` stays a real `<input>` (maxLength 4, uppercase, autocapitalize). It is drawn as four face-white card slots in the index face (for example a visually transparent input over four slot boxes, or slots rendered from the value with the input on top). Keyboard, paste and screen readers must work; the label "Room code" stays.
- Turn timer (host): a `role="radiogroup"` with `aria-label="Turn timer"`, `data-testid="select-timer"` and `data-value` = `timerToValue(current)`. Four buttons `role="radio"`, `aria-checked`, `data-testid="timer-option"`, `data-value` = `off|15|30|60`, labels from `timerLabel`. Tapping sends `{type:'settings', turn_timer}`. Non-hosts get no radiogroup; they see the timer value as text inside `screen-lobby`.
- Score pad: 12 numbered lines (`MAX_PLAYERS`); members fill lines 1..n in snapshot order; lines n+1..12 are ruled blanks; a navy rule under line 3 (`MIN_PLAYERS`) marks the minimum. Members keep `data-testid="member"` on the filled line.

## Messages/log: Design phase 2

- main: plan and interface written; D2-HOME and D2-LOBBY launched in parallel.
- main (D2-INTEGRATE): tsc, oxlint, vitest 93/93, full e2e 10/10 and lobby+leaderboard e2e 3/3 after the final fixes pass. Finish review: fix, then ship on the scored fixes. DESIGN.md and design.json merged by the documenter.
- lobby (D2-LOBBY): started; building Lobby.tsx plus web/src/screens/lobby/ (score pad, share strip, timer chips) and the e2e timer helpers.
- home (D2-HOME): Home.tsx rebuilt in Card Stock plus web/src/screens/home/CodeSlots.tsx (transparent real input over four face-white slots). Reuses primaryButton/secondaryButton from game/Sheet.tsx and CardBack from game/CardFace.tsx read-only. Leaderboard stays a button named "Leaderboard". tsc, oxlint, vitest green; screenshots checked at 390x844 and 360x740, empty and ?room=KX7Q.
- home (D2-HOME): request for main: secondaryButton has no disabled style; Home adds `disabled:text-faint disabled:shadow-[0_0_0_1.5px_var(--color-faint)]` locally. Consider folding that into Sheet.tsx.
- home (D2-HOME): done
- home (D2-HOME): fix round done. Code slots are now 5:7 portrait cards (about 76x106 at 390px), 7px radius, face-white with shadow-card, a small navy corner index at top-left and the big letter centred; dashed empty state, navy active ring and caret kept. A prefilled code deals in on mount with animate-drop staggered 70ms per slot. first-viewport at 390x844 passes (Home 100% visible, Join wholly visible). tsc, oxlint, vitest green.
- lobby (D2-LOBBY): note for main: `npx playwright test` refuses to start while another vite dev process for web/ runs (vite command-lock, "Found another Vite dev process"); I ran the lobby e2e through a scratch config that adds `--bypass-lock` to the dev command. Consider adding `--bypass-lock` to the webServer command in web/playwright.config.ts.
- lobby (D2-LOBBY): done. Lobby.tsx plus web/src/screens/lobby/{ScorePad,ShareStrip,TimerChips}.tsx and pad.ts (+ pad.test.ts); e2e chooseTimer/expectHostControls/startWithTimer and lobby.spec timer assertions now use the radiogroup data-value. tsc, oxlint, vitest (93) and e2e/lobby.spec.ts (2/2) pass. No shared token requests.
- lobby (D2-LOBBY): fix round done. Kick is now a pip text action (44px hit area, name "Kick <nickname>"); every line is 44px so the navy "3 to start" rule sits at the same y in every state; offline lines use the dim ground with grey number and name; "Needs 3–12 players." sits under the disabled Start and is linked with aria-describedby; navy/40 margin rule between numbers and names; pad title 22px bold Work Sans. Spacing trimmed so the host view with one player fits 412x915 without scrolling. tsc, oxlint, vitest (93) and lobby.spec (2/2, scratch config with --bypass-lock) pass. Screenshots in .impeccable/review/lobby-*.png.

## Plan: Phase 6 (startup script and tunnel), closed

| ID | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| P6-SETUP | Phase 6 interface below | main | done | none |
| P6-SERVER | FastAPI serves the built `web/dist` with an SPA fallback and cache headers; tests | server-agent | done | P6-SETUP |
| P6-SCRIPT | `scripts/start.sh` (build, server, tunnel, URLs, clean shutdown); tests with a fake `cloudflared` | script-agent | done | P6-SETUP |
| P6-INTEGRATE | Seams, full checks, live run with the real tunnel, README, comment grep | main | done | all |

Out of scope for Phase 6 (do not build): a named tunnel or stable domain; visual design; any change to game rules, rooms, the database or the web client's code.

File ownership (Phase 6):
- main: `COORDINATION.md` Plan and Interfaces, `README.md`, `pyproject.toml`, `.gitignore`, `web/package*.json`, `web/vite.config.ts`, `Discussions/**`.
- server-agent: `src/bluff/server/app.py`, new files under `src/bluff/server/`, `src/bluff/__init__.py`, new `tests/server/test_static.py`.
- script-agent: `scripts/**`, `tests/scripts/**`.
- Nobody touches `src/bluff/engine/**`, `src/bluff/server/rooms.py`, `db.py`, `snapshots.py`, `tests/engine/**`, existing `tests/server/**` files, or `web/**` (`web/e2e/live-bots.mjs` is the owner's personal untracked script: do not touch, run or commit it). Log a request if one needs a change.
- Everyone may append to the Messages/log section.

Verify: `uv run pytest` at the repo root; `bash -n scripts/start.sh`; in `web/`: `npm run build`.

## Interfaces: Phase 6 (serving the built app, startup script)

Everything in the earlier interfaces stays binding unless changed here.

### Serving `web/dist` (server-agent)

```python
def create_app(manager: RoomManager | None = None, web_dist: str | os.PathLike[str] | None = None) -> FastAPI
```

- `web_dist` defaults to `os.environ.get("BLUFF_WEB_DIST", "web/dist")`, resolved to an absolute path when `create_app` runs.
- All existing `/api/...` and `/ws/...` routes keep working unchanged and take priority.
- The static handler is registered after them and answers `GET` and `HEAD` for every other path:
  - If `<web_dist>/index.html` does not exist (checked per request), it answers 404 `{"detail": "Not Found"}`. The app still starts, and one warning is logged on the `bluff` logger at startup.
  - A path under `/api/` that matches no route answers 404 `{"detail": "Not Found"}`, never `index.html`.
  - A path naming an existing regular file inside `web_dist` serves that file with its guessed content type. Paths that resolve outside `web_dist` (`..`, encoded `%2e%2e`, symlinks out) are never served; they get the fallback below.
  - Any other path (including `/`, `/?room=ABCD`, `/some/unknown`) serves `index.html` with status 200.
  - `index.html` (direct or fallback) is sent with `Cache-Control: no-cache`. Files under `assets/` are sent with `Cache-Control: public, max-age=31536000, immutable`. Other files get no `Cache-Control` header.
- `bluff.main()` is unchanged apart from anything needed for the above (`BLUFF_HOST`, `BLUFF_PORT` keep their meaning).

### `scripts/start.sh` (script-agent)

- Bash, `set -euo pipefail`, executable, runs correctly from any working directory (it `cd`s to the repo root).
- Environment knobs:
  - `BLUFF_PORT` (default `8000`), `BLUFF_HOST` (default `0.0.0.0`, so phones on the Wi-Fi can reach it), `BLUFF_DB` passed through untouched.
  - `BLUFF_SKIP_BUILD=1` skips the web build. `BLUFF_NO_TUNNEL=1` skips cloudflared.
  - `CLOUDFLARED` names the cloudflared binary (default `cloudflared`).
- Steps:
  1. Check `uv` exists, and `npm` too unless the build is skipped; exit 1 with a clear message otherwise.
  2. Build: `npm ci` in `web/` if `web/node_modules` is missing, then `npm run build` in `web/`.
  3. Start `uv run bluff` in the background with `BLUFF_HOST` and `BLUFF_PORT`; wait up to 30 s for `http://127.0.0.1:$BLUFF_PORT/api/health` to answer 200. If it does not, or the server exits, stop everything and exit 1.
  4. Unless skipped, start `$CLOUDFLARED tunnel --no-autoupdate --url http://127.0.0.1:$BLUFF_PORT` in the background, its output going to a log file in a `mktemp -d` folder. Wait up to 60 s for the first `https://<sub>.trycloudflare.com` URL in that log. If cloudflared is missing, exits, or no URL appears in time, keep running without the tunnel.
  5. Print exactly these lines (labels binding for tests), then keep running:
     ```
     Bluff is running.
     App URL: https://<sub>.trycloudflare.com
     LAN URL: http://<lan-ip>:<port>
     Local URL: http://127.0.0.1:<port>
     Press Ctrl+C to stop.
     ```
     With no tunnel: `App URL: unavailable (<short reason>)`. With no LAN address found: `LAN URL: unavailable`.
  - The LAN IP is the first non-loopback IPv4 address (`hostname -I`, else `ip -4 route get 1.1.1.1` `src`, else macOS `ipconfig getifaddr en0`).
- Shutdown: on `INT` or `TERM` it stops the server and the tunnel (whole process trees, no orphans), removes the temp folder and exits 0. If the server dies on its own, it stops the tunnel and exits 1. If the tunnel dies later, it prints `Tunnel stopped; LAN URL still works.` and keeps the server running.

## Plan: Phase 5 (SQLite stats, leaderboard, match history), closed

| ID | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| P5-SETUP | Phase 5 interface below, `web/src/protocol.ts` types, `.gitignore` | main | done | none |
| P5-SERVER | `db.py` (schema, record, queries), recording a finished match from the room, REST routes, `BLUFF_DB` | server-agent | done | P5-SETUP |
| P5-SERVER-TESTS | Tests for the database, recording from real matches over WebSocket, and both REST routes | server-test-agent | done | interface only; runs against P5-SERVER |
| P5-WEB | `api.ts` typed calls, Leaderboard screen with standings and match history, unit tests | web-agent | done | P5-SETUP |
| P5-E2E | Fresh database per Playwright run; a test that plays a match and checks the leaderboard and history | e2e-agent | done | P5-SERVER, P5-WEB |
| P5-INTEGRATE | Seams, full checks, comment grep | main | done | all |

Out of scope for Phase 5 (do not build): serving `web/dist` and the tunnel (Phase 6); visual design (later session); any change to game rules, the pause or the turn timer.

File ownership (Phase 5):
- main: `COORDINATION.md` Plan and Interfaces, `web/src/protocol.ts`, `web/package*.json`, `web/vite.config.ts`, `pyproject.toml`, `.gitignore`, `Discussions/**`.
- server-agent: `src/bluff/server/**`, `src/bluff/__init__.py`.
- server-test-agent: `tests/server/**`.
- web-agent: `web/src/api.ts`, `web/src/api.test.ts`, `web/src/screens/Leaderboard.tsx`, new files under `web/src/screens/` for this screen and its tests.
- e2e-agent: `web/e2e/**` (not `web/e2e/live-bots.mjs`, the owner's personal untracked script: do not touch, run or commit it), `web/playwright.config.ts`.
- Nobody touches `src/bluff/engine/**`, `tests/engine/**`, `web/src/game/**`, or the other web-core files (`App.tsx`, `session.ts`, `useRoom.ts`, other screens, `components/**`). Log a request if one of them needs a change; main decides and makes it.
- Everyone may append to the Messages/log section.

Verify: `uv run pytest` at the repo root; in `web/`: `npm run build`, `npm test`, `npx oxlint`, and for P5-E2E `npx playwright test`.

## Interfaces: Phase 5 (stats database, leaderboard and history)

Everything in the earlier interfaces stays binding unless changed here.

### Database (`src/bluff/server/db.py`, stdlib `sqlite3` only)

```python
@dataclass(frozen=True)
class PlayerResult:
    nickname: str
    seat: int
    result: Literal["placed", "unplaced", "leaver"]
    placement: int | None
    rank_order: int
    avg_finish_value: int
    successful_challenges: int
    caught_bluffing: int
    bluffs_got_away: int

class Database:
    def __init__(self, path: str) -> None
    def record_match(self, started_at: float, ended_at: float, results: list[PlayerResult]) -> int
    def leaderboard(self) -> list[dict]
    def matches(self, limit: int = 20) -> list[dict]
    def close(self) -> None
```

- `path` is a file path or `":memory:"`. The constructor creates the parent folder if needed and the tables if missing (`CREATE TABLE IF NOT EXISTS`), turns on foreign keys, and opens one connection with `check_same_thread=False`. Every method runs under the database's own `threading.Lock`; `record_match` is one transaction.
- `started_at` and `ended_at` are Unix epoch seconds (wall clock). They are stored and returned as ISO 8601 UTC strings with second precision, like `"2026-12-02T10:15:04Z"`.
- Schema:

```sql
players(id INTEGER PRIMARY KEY, nickname TEXT NOT NULL, nickname_key TEXT NOT NULL UNIQUE)
matches(id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, ended_at TEXT NOT NULL, player_count INTEGER NOT NULL)
match_players(
  match_id INTEGER NOT NULL REFERENCES matches(id),
  player_id INTEGER NOT NULL REFERENCES players(id),
  seat INTEGER NOT NULL,
  result TEXT NOT NULL CHECK (result IN ('placed', 'unplaced', 'leaver')),
  placement INTEGER,
  rank_order INTEGER NOT NULL,
  avg_finish_value INTEGER NOT NULL,
  successful_challenges INTEGER NOT NULL,
  caught_bluffing INTEGER NOT NULL,
  bluffs_got_away INTEGER NOT NULL,
  PRIMARY KEY (match_id, player_id)
)
```

- `nickname_key` is `nickname.casefold()`. `record_match` inserts a player if the key is new, and otherwise updates `players.nickname` to the casing used in this match (the leaderboard shows the latest casing).
- `player_count` is the number of seats at the start.
- `seat` is the 0-based index in the match's seat order. `rank_order` is the 0-based index in `match.ranking()`, so history lists players exactly as Results did.
- `avg_finish_value`: placed → `placement`; unplaced → `podium_size + 1`; leaver → `podium_size + 2` (one below the unplaced players; main's decision, the docs are silent on leavers).

`leaderboard()` returns one entry per player with at least one recorded match:

```
{"nickname": str, "matches_played": int, "wins": int, "average_finish": float,
 "successful_challenges": int, "caught_bluffing": int, "bluffs_got_away": int}
```

- `wins` counts `placement = 1`. `average_finish` is the mean of `avg_finish_value`, rounded to 2 decimals. The three stats are totals.
- Order: `wins` descending, then `average_finish` ascending, then `matches_played` descending, then `nickname_key` ascending.

`matches(limit)` returns the most recent matches first (by `ended_at`, then `id`, both descending), at most `limit`:

```
{"id": int, "started_at": str, "ended_at": str, "player_count": int,
 "players": [{"nickname": str, "seat": int, "result": "placed" | "unplaced" | "leaver", "placement": int | null,
              "successful_challenges": int, "caught_bluffing": int, "bluffs_got_away": int}]}
```

- `players` is in `rank_order`.

### Recording (`src/bluff/server/rooms.py`)

```python
class RoomManager:
    def __init__(self, clock=time.monotonic, rng=None, reveal_seconds=3.0, review_seconds=10.0,
                 db: Database | None = None, wall_clock: Callable[[], float] = time.time) -> None
```

- `RoomManager` hands `db` and `wall_clock` to every room it creates. With `db=None` nothing is recorded (existing tests keep working unchanged).
- `start` stores `wall_clock()` as the match's start time.
- A match is recorded exactly once, at the moment the engine emits `MatchEnded` (whatever caused it: a play, a pass, a challenge, a timeout, a leave or a kick), not at the end of the reveal. `ended_at` is `wall_clock()` then. A match that never ends (room swept, everyone gone) is never recorded.
- Nicknames come from the room's `seat_names`; stats from `match.stats`; standings from `match.ranking()`; podium size from `match.podium_size`.
- If the write raises `sqlite3.Error`, the room logs it with `logging.getLogger("bluff")` and carries on; the game is never affected.

### App (`src/bluff/server/app.py`, `src/bluff/__init__.py`)

```python
def create_app(manager: RoomManager | None = None) -> FastAPI
```

- With no manager, `create_app` builds `Database(os.environ.get("BLUFF_DB", "data/bluff.db"))` and `RoomManager(db=that)`. With a manager, it uses `manager.db` (possibly `None`). The lifespan closes a database it created itself.
- `GET /api/leaderboard` → 200 `db.leaderboard()`, or `[]` when there is no database.
- `GET /api/matches?limit=N` → 200 `db.matches(N)`, `[]` without a database. `limit` defaults to 20 and must be 1..100, otherwise 422 (FastAPI query validation).
- `data/` and `*.db` are git-ignored. The default path is relative to the working folder, so `uv run bluff` from the repo root writes `data/bluff.db`.

### Web

- `web/src/protocol.ts` (main) adds `LeaderboardEntry`, `MatchRecord` and `MatchRecordPlayer` with exactly the JSON shapes above.
- `api.ts`: `getLeaderboard(): Promise<LeaderboardEntry[]>`, `getMatches(limit?: number): Promise<MatchRecord[]>`.
- Leaderboard screen (reached from Home as now; `Leaderboard({ onBack })` props unchanged):
  - Loads both lists in parallel. One loading state, and one error message if either fails.
  - **Standings**: a table with rank (1, 2, 3… in server order), nickname, matches played, wins, average finish (2 decimals), successful challenges, caught bluffing, bluffs got away. It scrolls sideways on a narrow phone. Empty: "No matches played yet".
  - **Recent matches**: newest first. Each shows the end date and time in the browser's local time, the player count, and the players in order with their place ("1st", "2nd"…), "unplaced" or "left". Empty: nothing beyond the standings' empty text.
  - Back button as now.
- Test ids (binding): `leaderboard-row` (with `data-nickname`), `leaderboard-empty`, `match-row` (with `data-match-id`), `match-player` (inside `match-row`, with `data-nickname` and `data-result`). `screen-leaderboard` stays.

## Plan: Phase 4 (reveal, pile review, turn timer, reconnects), closed

| ID | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| P4-SETUP | Phase 4 interface below, `web/src/protocol.ts` updated | main | done | none |
| P4-SERVER | Pause (reveal + review), turn timer, `tick()`, ticker task, lock, snapshot fields | server-agent | done | P4-SETUP |
| P4-SERVER-TESTS | New tests for pause, review, timer, reconnect and host-transfer edges; update existing `tests/server/**` for the pause | server-test-agent | done | interface only; runs against P4-SERVER |
| P4-GAME | Reveal overlay, pile review overlay with skip, review banner, turn countdown, actions hidden while paused | game-agent | done | P4-SETUP |
| P4-E2E | Update the Playwright suite for the pause; add reveal/review, turn-timer and reconnect-during-review tests | e2e-agent | done | P4-SERVER, P4-GAME |
| P4-INTEGRATE | Seams, full checks, comment grep | main | done | all |

Out of scope for Phase 4 (do not build): SQLite and real leaderboard data (Phase 5); serving `web/dist` and the tunnel (Phase 6); visual design and animations beyond a plain fade (later session).

File ownership (Phase 4):
- main: `COORDINATION.md` Plan and Interfaces, `web/src/protocol.ts`, `web/package*.json`, `web/vite.config.ts`, `pyproject.toml`, `Discussions/**`.
- server-agent: `src/bluff/server/**`, `src/bluff/__init__.py`.
- server-test-agent: `tests/server/**`.
- game-agent: `web/src/game/**`.
- e2e-agent: `web/e2e/**`, `web/playwright.config.ts` (not `web/e2e/live-bots.mjs`, which is the owner's personal untracked script: do not touch, run or commit it).
- Nobody touches `src/bluff/engine/**`, `tests/engine/**`, or the web-core files (`web/src/App.tsx`, `api.ts`, `session.ts`, `useRoom.ts`, `screens/**`, `components/**`). Log a request if one of them needs a change; main decides and makes it.
- Everyone may append to the Messages/log section.

Verify: `uv run pytest` at the repo root; in `web/`: `npm run build`, `npm test`, `npx oxlint`, and for P4-E2E `npx playwright test`.

## Interfaces: Phase 4 (changes to the Server and Web interfaces)

Everything in "Interfaces: Server (Phase 2)" and "Interfaces: Web (Phase 3)" stays binding unless changed here.

### Server

```python
class RoomManager:
    def __init__(self, clock=time.monotonic, rng=None, reveal_seconds: float = 3.0, review_seconds: float = 10.0) -> None
    def tick(self) -> Outbox
```

- Every public `RoomManager` method (`create_room`, `join_room`, `room_info`, `connect`, `disconnect`, `handle`, `sweep`, `tick`) runs under one `threading.Lock` held by the manager, because Starlette's TestClient runs sockets and the lifespan on different threads.
- `tick()` reads `clock()` once and, for every room, handles every deadline that is due (`deadline <= now`), in time order, repeating until nothing is due. It returns one `Outbox` with everything to send. Tests drive it with a fake clock; nothing else advances time.
- The app lifespan runs a ticker task next to the sweep task: every 0.2 s it calls `manager.tick()` and delivers the outbox with the existing thread-safe `deliver`.

Pause (reveal, then pile review):
- A successful `challenge` action applies the engine events at once (as now), then puts the room into a pause:
  1. Reveal stage: `reveal_seconds` long. The `reveal` one-off message is sent at the start, as in Phase 2.
  2. Review stage, only if a pile was taken (`PileTaken`), the match is not over, and the taker is a connected member: `review_seconds` long. `pile_review` is sent to the taker when this stage starts (not at challenge time any more).
  3. Pause end: the room leaves the pause. If the challenge ended the match, phase becomes `results` now (it stays `playing` during the reveal, with `match.is_over` true). Otherwise the claim log is cleared, `turn_toast` goes to the current turn holder, and their turn timer starts.
- Each stage change and the pause end push snapshots to everyone.
- While the room is paused, `turn_toast` messages from any event are held back; only the one at pause end is sent. The claim log keeps the challenged round's entries until pause end (`RoundStarted` during a pause does not clear it; the pause end does).
- During a pause, `call_play`, `play`, `pass` and `challenge` are rejected with `"wait for the next round"` (after their field validation and the `"not playing"` check). `kick` and `leave` stay allowed.
- `skip_review`: allowed only for the reviewer during the review stage; it ends the pause at once. Anyone else, or at any other time: error `"nothing to review"`.
- The review stage also ends at once if the reviewer disconnects, leaves or is kicked.
- If any action or timeout ends the match outside a challenge, phase becomes `results` at once and any pause is dropped (as in Phase 2).
- `rematch` and `start` begin with no pause and no turn deadline.

Turn timer:
- `settings.turn_timer` T (15, 30 or 60) applies while the phase is `playing`, the match is not over and the room is not paused. Off (`null`) means no deadline ever.
- The deadline is set to `now + T` whenever a turn starts for a player (every `TurnStarted` outside a pause, including the first lead at `start`, and at pause end). The same player getting the turn again restarts it.
- The timer keeps running when the turn holder is disconnected (grilling Q17).
- On expiry the server applies `match.timeout(turn_holder)` like a normal action: events, one-off messages, snapshots to everyone. A play made by a timeout is logged in the claim log with `timed_out: true`; a timed-out pass already has it.

Snapshot additions (inside `match`, `null` when not applicable):

```
"turn_ends_in": float | null,
"pause": null | {
  "kind": "reveal" | "review",
  "ends_in": float,
  "reveal": {"challenger": pid, "placer": pid, "cards": [Card], "success": bool, "pile_taker": pid | null},
  "reviewer": pid | null,
  "review_cards": [Card] | null
}
```

- `turn_ends_in`: seconds left on the current turn at the moment the snapshot is built, rounded to 0.1, never below 0. `null` when the timer is off, the room is paused, or the match is over.
- `pause.ends_in`: seconds left in the current stage, rounded to 0.1, never below 0.
- `pause.reveal` is the same data as the `reveal` message, present in both stages.
- `pause.reviewer` is the pile taker during the review stage, else `null`.
- `pause.review_cards` is the taken pile in play order, only in the reviewer's own snapshot during the review stage; `null` for everyone else and in the reveal stage.
- A member who reconnects during a pause gets the pause in their snapshot (the reviewer sees the review again).

### Web

- `web/src/protocol.ts` (main) adds `PauseView`, `RevealView`, `MatchView.turn_ends_in`, `MatchView.pause`.
- The client treats the snapshot as the source of truth for the pause and the timer; the `reveal` and `pile_review` one-off messages stay ignored by `useRoom`. Countdowns count down locally from the snapshot's `ends_in` / `turn_ends_in`, starting when that snapshot arrives, and stop at 0.
- Game screen (game-agent), while `match.pause` is non-null Call, Play, Pass and Challenge are hidden; selecting cards, Clear and Leave still work.
  - Reveal stage, everyone: an overlay with the revealed cards face up, the verdict ("Bluff caught!" when `success`, "Truth!" otherwise), who challenged whom, and who takes the pile ("Ravi takes the pile") or "Pile set aside" when `pile_taker` is null, with a seconds countdown.
  - Review stage, reviewer (`pause.review_cards` non-null): a full-screen overlay "Your pile review" with the cards in play order (no names, no claims) and a countdown. Tapping anywhere on it sends `skip_review` once.
  - Review stage, everyone else: a banner "Ravi is reviewing the pile · 8s" (you: no banner, you have the overlay).
  - Turn timer: when `turn_ends_in` is non-null, a countdown "12s" on the turn holder's opponent chip, and on your own status line when it is your turn. Below 5 s it is shown in red.
  - Claim log: the "(timed out)" suffix already exists and now appears on plays too.
- New binding test ids: `reveal` (overlay root, with `data-success="true|false"`), `reveal-card` (with `data-card-id`), `reveal-verdict`, `reveal-taker`, `pause-countdown`, `pile-review` (reviewer overlay root; tapping it sends `skip_review`), `review-card` (with `data-card-id`, in order), `review-banner`, `turn-countdown` (on the chip or your status line, with `data-player-id`). The opponent chip gets `data-turn="true"` when it is that player's turn, and your status line gets `data-testid="my-status"` with `data-turn="true"` on your turn.

## Plan: Phase 3 (React game screen), closed

P3-SETUP, P3-CORE, P3-GAME, P3-E2E, P3-INTEGRATE all done. The Web interface below is still binding except where the Phase 4 interface changes it.

## Interfaces: Web (Phase 3)

Wire types are in `web/src/protocol.ts` (binding, owned by main; it mirrors the Server interface below). Import from it; do not redefine wire shapes.

Dev setup: `uv run bluff` serves on `127.0.0.1:8000`; `npm run dev` in `web/` serves the client and proxies `/api` and `/ws` to it. The client always uses relative URLs (`/api/...`) and builds the socket URL from `window.location` (`ws:` or `wss:` matching `http:`/`https:`).

### Session (`web/src/session.ts`, web-core-agent)

- `localStorage["bluff.nickname"]`: last nickname used, prefilled on Home.
- `localStorage["bluff.seats"]`: JSON `{ [code]: { token, player_id } }`.
- The current room is in the URL as `?room=CODE`. Share link = `${window.location.origin}/?room=CODE`.
- On load, `?room=CODE` with a stored seat for that code reconnects automatically. With no stored seat, Home opens with the code prefilled for joining.
- A seat is forgotten (removed from storage and the URL cleared back to Home) on close 4001 (invalid), close 4003 or `kicked`, and after the player's own `leave`.

### Connection (`web/src/useRoom.ts`, web-core-agent)

```ts
export type RoomStatus = 'connecting' | 'open' | 'reconnecting' | 'replaced' | 'gone'
export type Notice = { id: number; message: string }
export type RoomConnection = {
  status: RoomStatus
  snapshot: Snapshot | null
  send: (action: ClientAction) => void
  turnToast: number
  error: Notice | null
}
export function useRoom(code: string, token: string, onGone: (reason: 'invalid' | 'kicked' | 'left') => void): RoomConnection
```

- `send` stamps `seq`, starting at 1 for every new socket and increasing by 1. Actions sent while not open are dropped.
- `turnToast` increases by 1 on every `turn_toast` message (the Game screen shows "Your turn now" whenever it changes).
- `error` is the latest `error` message as a fresh `Notice` (new `id` each time).
- Unexpected close: status `reconnecting`, retry after 1 s, 2 s, then every 3 s, keeping the last snapshot on screen. Close 4000: status `replaced` (another tab took the seat), no retry, show "Opened in another tab" with a Reconnect button. Close 4001 / 4003 / `kicked` / own `leave`: status `gone`, call `onGone`.
- `reveal` and `pile_review` messages are ignored in Phase 3.

### Screens

- Routing is plain React state, no router library: no room → Home (or Leaderboard); room → by `snapshot.phase`: `lobby` → Lobby, `playing` → Game, `results` → Results.
- The error toast is global (web-core-agent, `web/src/components/`), shown for about 3 s for every new `error` notice, on every screen.
- Home: nickname, Create room, Join with code, Leaderboard link. REST errors show inline with the server's `detail`.
- Lobby: room code, share link with a copy button, members with host and disconnected markers, host-only turn timer select (Off/15/30/60), kick buttons, Start (host, enabled at 3–12), Leave.
- Results: ranking (place, nickname, placed/unplaced/leaver), Rematch (host only), Leave.
- Leaderboard: calls `GET /api/leaderboard`; it returns `[]` until Phase 5, so it shows "No matches played yet".

### Game screen (`web/src/game/`, game-agent)

```ts
export type GameScreenProps = {
  snapshot: Snapshot
  send: (action: ClientAction) => void
  turnToast: number
}
export function GameScreen(props: GameScreenProps): JSX.Element
```

Exported from `web/src/game/GameScreen.tsx`. It renders only when `snapshot.match` is non-null. The App passes these props and nothing else.

Contents (Glossary terms, Plan Phase 3, grilling Q46–Q52, Q55):
- Opponents strip: every seat except you, in turn order starting from the seat after you. Chip: nickname, card count, turn ring, challenge-right marker, disconnected badge, 🏁 and place when finished, pulsing "Last cards!" when `pending`, dimmed "left" for leavers.
- Centre pile: round rank badge (plural name, e.g. "KINGS", "TENS", "TWOS"; "No call yet" before the call) and "Pile: N".
- Claim log sidebar behind a toggle button: lines like "Ravi: 3 Kings" (call marked), "Asha: pass", "(timed out)" when set. Cleared each round by the server.
- Hand as rank stacks 2→A then Jokers, each with a count badge like "K ×3" and its suits. Tapping a stack lifts its next unselected card (lowest id); tapping a lifted card puts it back; Clear empties the selection. Selected ids that left the hand are dropped automatically. The hand is not highlighted by round rank.
- Your own status line: nickname, card count, finished/place or last-cards state.
- Actions, shown only when they apply:
  - Call (you are lead and `pile_count == 0` and it is your turn, at least 1 card lifted): opens a 13-rank grid (2…A, no Joker); pick a rank, confirm, sends `call_play` with the lifted cards. Then the selection clears.
  - Play (your turn, `pile_count > 0`, at least 1 card lifted): sends `play`, then clears.
  - Pass (your turn, `pile_count > 0`): sends `pass`.
  - Challenge (`challenge_right == you`): "Are you sure?" confirmation, then `challenge`.
  - Leave (not finished and not a leaver): "Are you sure? Your cards will be set aside" confirmation, then `leave`. A finished player gets a plain Leave that sends `leave` without confirmation.
- Turn toast "Your turn now" when `turnToast` changes, fading after about 6 s.
- Pure logic in `web/src/game/logic.ts` with vitest tests in `web/src/game/logic.test.ts`: building stacks, selection add/remove/clear/prune, opponent ordering, rank plural names, claim text, which actions are available.
- Stable `data-testid` attributes for the e2e test (binding): `opponent-chip` (with `data-player-id`), `round-rank`, `pile-count`, `hand-stack` (with `data-rank`, value `"joker"` for Jokers), `lifted-card` (with `data-card-id`), `btn-call`, `rank-option` (with `data-rank`), `btn-confirm-call`, `btn-play`, `btn-pass`, `btn-challenge`, `btn-confirm-challenge`, `btn-leave`, `btn-confirm-leave`, `btn-clear`, `btn-claim-log`, `claim-log`, `turn-toast`.
- Core screen test ids (binding, web-core-agent): `input-nickname`, `btn-create`, `input-code`, `btn-join`, `room-code`, `share-link`, `member` (with `data-player-id`), `btn-kick` (with `data-player-id`), `select-timer`, `btn-start`, `btn-rematch`, `btn-leave-room`, `ranking-row`, `error-toast`, `screen-home`, `screen-lobby`, `screen-game`, `screen-results`, `screen-leaderboard`, `status-banner`.

## Plan: Phase 2 (rooms and lobby over REST + WebSocket), closed

| ID | Task | Owner | Status | Depends on |
|---|---|---|---|---|
| P2-SETUP | Add `fastapi`, `uvicorn[standard]`, dev `httpx` | main | done | none |
| P2-SERVER | Implement `src/bluff/server/**` and `bluff.main()` to the Server interface below | server-agent | done | P2-SETUP |
| P2-TESTS | Write `tests/server/**` from the Server interface, then run against P2-SERVER | server-test-agent | done | interface only; runs after P2-SERVER |
| P2-INTEGRATE | Resolve disagreements, full test run, check for comments | main | done | P2-SERVER, P2-TESTS |

Out of scope for Phase 2 (do not build): reveal/pile-review pauses and `skip_review` behaviour, turn timer countdown and timeouts (Phase 4), SQLite and real leaderboard/match data (Phase 5), the web app (Phase 3), serving built files and the tunnel (Phase 6).

File ownership (Phase 2):
- server-agent: `src/bluff/server/**`, `src/bluff/__init__.py`.
- server-test-agent: `tests/server/**`.
- Nobody touches `src/bluff/engine/**` or `tests/engine/**`. If the engine looks wrong, log it; main decides.
- main: `pyproject.toml`, `uv.lock`, `COORDINATION.md` Plan and Interfaces sections, `Discussions/**`.
- Everyone may append to the Messages/log section.

Verify: `uv run pytest` from the repo root (engine suite must stay green).

## Plan: Phase 1 (rules engine), closed

P1-SETUP, P1-ENGINE, P1-TESTS, P1-INTEGRATE all done. 321 tests passing. Engine interface below is still binding.

## Interfaces: Server (Phase 2)

Package `bluff.server`. Exports `create_app` and `RoomManager` from `bluff/server/__init__.py`.

```python
def create_app(manager: RoomManager | None = None) -> FastAPI
class RoomManager:
    def __init__(self, clock: Callable[[], float] = time.monotonic, rng: random.Random | None = None) -> None
    rooms: dict[str, Room]
    def sweep(self) -> list[str]
class Room:
    code: str
    phase: Literal["lobby", "playing", "results"]
    host: str | None
    match: Match | None
```

- `create_app()` with no argument makes its own `RoomManager`. Tests pass a manager built with a seeded `rng` and a fake `clock` so they can inspect `manager.rooms[code].match` and drive `sweep()`.
- The `rng` is used for room codes, player ids, tokens may use `secrets`, and is passed to `Match.new` so deals are reproducible.
- The app runs `manager.sweep()` every 60 s from a lifespan background task. `sweep()` deletes rooms where nobody has been connected for 1800 s (by `clock`) and returns the deleted codes. A room whose members list becomes empty is deleted immediately, not by the sweep.
- `bluff.main()` runs `uvicorn.run("bluff.server:create_app", factory=True, host=os.environ.get("BLUFF_HOST", "127.0.0.1"), port=int(os.environ.get("BLUFF_PORT", "8000")))`.
- All room logic is synchronous and runs on the event loop without awaiting between reading state, changing it and building the outgoing messages, so no locks are needed.

### Identity

- Room code: 4 characters from `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, unique among live rooms. Every route and the WebSocket accept the code in any case and upper-case it.
- Player id: a short public id (8 hex chars), used everywhere in messages and as the engine player id.
- Player token: secret (`secrets.token_urlsafe(16)`). Never appears in any snapshot or event.
- Nickname: trimmed, 1 to 20 characters after trimming. Unique within a room, compared case-insensitively. The original casing is kept for display.
- Members: the players currently belonging to the room, in join order. Max 12.

### REST

All bodies and responses are JSON. Errors use FastAPI's `{"detail": "<message>"}`.

| Route | Success | Errors |
|---|---|---|
| `POST /api/rooms` body `{"nickname"}` | 200 `{"code", "token", "player_id"}`; creator is host | 422 bad nickname |
| `POST /api/rooms/{code}/join` body `{"nickname"}` | 200 `{"code", "token", "player_id"}` | 404 `"room not found"`; 409 `"match started"` (phase is not lobby), `"room full"`, `"nickname taken"`; 422 bad nickname |
| `GET /api/rooms/{code}` | 200 `{"code", "exists", "joinable", "player_count"}`. Unknown room: `exists=false, joinable=false, player_count=0` | none |
| `GET /api/health` | 200 `{"status": "ok"}` | none |
| `GET /api/leaderboard` | 200 `[]` until Phase 5 | none |
| `GET /api/matches` | 200 `[]` until Phase 5 | none |

`joinable` is true only in the lobby phase with fewer than 12 members. `player_count` is the member count.

### WebSocket `/ws/rooms/{code}?token=<token>`

Connecting:
- The server always accepts the socket. Unknown room or a token that is not a current member: send `{"type": "error", "seq": null, "message": "invalid room or token"}` and close with code 4001.
- A valid connection marks the member connected and sends snapshots to every connected member.
- If the same member already has an open socket, the old one is closed with code 4000 and the new one replaces it.
- Disconnecting marks the member disconnected (seat kept) and sends snapshots to the others. If the host disconnects, the host passes to the longest-connected connected member, if any.

Client → server: JSON object `{"type": str, "seq": int, ...}`.

- `seq` is per connection and must increase. A message whose `seq` is less than or equal to the last `seq` seen on that connection is ignored silently (no reply, no snapshot). A message without an integer `seq`, or that is not a JSON object, gets `error` with `seq: null` and does not move the last seq. Every other message moves the last seq, even if it then fails.
- The last seq resets on every new connection.

| type | Extra fields | Allowed when |
|---|---|---|
| `kick` | `player_id` | Host only. Lobby: any member except the host. Playing: only a disconnected member who is still in the match and not finished; applied as an engine `leave` and they are removed from the room. Not in results. |
| `settings` | `turn_timer`: `null`, `15`, `30` or `60` | Host only, lobby only. Stored for Phase 4. |
| `start` | none | Host only, lobby only, 3 to 12 members. Seats are members in join order. `Match.new(member_ids, rng)`. Phase becomes `playing`. |
| `rematch` | none | Host only, results only. Phase becomes `lobby`, match cleared, members kept, settings kept. |
| `call_play` | `card_ids: list[int]`, `rank: str` (`"2"`..`"10"`, `"J"`, `"Q"`, `"K"`, `"A"`) | Playing. Unknown rank string gets error `"invalid rank"`. |
| `play` | `card_ids: list[int]` | Playing. |
| `pass` | none | Playing. |
| `challenge` | none | Playing. |
| `skip_review` | none | Phase 4. For now always error `"nothing to review"`. |
| `leave` | none | Any phase. Lobby/results: removed from the room. Playing and still in the match and not finished: engine `leave`, then removed from the room. Playing and finished or already a leaver: removed from the room only. The leaving socket is closed with code 1000 after the update is sent to the others. |

- Unknown `type` gets error `"unknown action"`. Missing or wrongly typed fields get error `"invalid message"`.
- `ActionError.message` is sent as the error message for engine rejections. Server-level rejections use: `"not host"`, `"not in lobby"`, `"not playing"`, `"not in results"`, `"need 3 to 12 players"`, `"cannot kick yourself"`, `"no such player"`, `"player is connected"`.
- A rejected action changes nothing and produces only the `error` to the sender (no snapshots).
- Removing a member (leave, kick): if they were host, the host passes to the longest-connected connected member, else to the first remaining member in join order. If no members remain the room is deleted.
- Kick: the kicked socket gets `{"type": "kicked"}` and is closed with code 4003. Their token stops working.
- When the match ends, phase becomes `results`.

Server → client:

```
{"type": "snapshot", "snapshot": Snapshot}
{"type": "reveal", "challenger": pid, "placer": pid, "cards": [Card], "success": bool, "pile_taker": pid | null}
{"type": "pile_review", "cards": [Card]}
{"type": "turn_toast"}
{"type": "error", "seq": int | null, "message": str}
{"type": "kicked"}
```

- `Card` is `{"id": int, "rank": str | null, "suit": str | null}` (`null` rank and suit for a Joker).
- After a successful action: first the one-off events, then a snapshot to every connected member.
- `reveal` goes to every connected member on each `Challenged`. `pile_taker` is the `PileTaken` player in the same action, or `null` if the pile was set aside.
- `pile_review` goes only to the `PileTaken` player, with `PileTaken.cards` in play order.
- `turn_toast` goes to the player named by each `TurnStarted` in the action's events.

Snapshot (built per recipient; never contains another player's cards or any token):

```
{
  "code": str,
  "phase": "lobby" | "playing" | "results",
  "host": pid | null,
  "settings": {"turn_timer": null | 15 | 30 | 60},
  "you": pid,
  "members": [{"player_id", "nickname", "connected": bool}],
  "match": null | {
    "seats": [{"player_id", "nickname", "card_count": int, "connected": bool,
               "status": "active" | "pending" | "finished" | "leaver", "place": int | null}],
    "lead": pid | null,
    "turn": pid | null,
    "challenge_right": pid | null,
    "last_placer": pid | null,
    "round_rank": str | null,
    "pile_count": int,
    "claim_log": [{"player": pid, "kind": "play" | "pass", "count": int | null, "call": bool, "timed_out": bool}],
    "hand": [Card],
    "podium_size": int,
    "is_over": bool,
    "ranking": null | [{"player_id", "nickname", "result": "placed" | "unplaced" | "leaver", "place": int | null}]
  }
}
```

- `members` in join order. `match.seats` in seat order and keeps leavers (with their nickname) after they leave the room; `connected` is false for anyone not a current connected member.
- `hand` is the recipient's own hand, sorted by rank order 2→A then Jokers, then by id. Empty if the recipient has no seat.
- `claim_log` is the current round's plays and passes in order, built from `Played` and `Passed` events, and cleared on every `RoundStarted`. A play has `count = len(card_ids)`; a pass has `count = null`. Round rank is in `round_rank`, not repeated per entry.
- `ranking` is `match.ranking()` once `is_over`, else `null`.

## Interfaces: Engine (Phase 1)

Package: `bluff.engine`. Pure Python 3.11 stdlib. No I/O, no asyncio, no printing. Everything below is importable from `bluff.engine` directly.

### Cards (`bluff/engine/cards.py`)

```python
class Rank(StrEnum):
    TWO = "2"; THREE = "3"; FOUR = "4"; FIVE = "5"; SIX = "6"; SEVEN = "7"
    EIGHT = "8"; NINE = "9"; TEN = "10"; JACK = "J"; QUEEN = "Q"; KING = "K"; ACE = "A"

class Suit(StrEnum):
    SPADES = "S"; HEARTS = "H"; DIAMONDS = "D"; CLUBS = "C"

@dataclass(frozen=True)
class Card:
    id: int
    rank: Rank | None
    suit: Suit | None
    @property
    def is_joker(self) -> bool: ...

def deck_count(player_count: int) -> int
def build_deck(player_count: int) -> list[Card]
def deal(player_ids: list[str], rng: random.Random) -> dict[str, list[Card]]
```

- A Joker is `Card(id, None, None)`. Every other card has both rank and suit.
- `Rank` order 2 < … < A is the declaration order (`list(Rank)`).
- `deck_count`: 3–4 → 1, 5–8 → 2, 9–12 → 3. Anything outside 3–12 raises `ValueError`.
- `build_deck`: `deck_count * 52` ranked cards plus `deck_count * 2` jokers. Ids are `0..N-1`, all unique.
- `deal`: shuffles a fresh deck with `rng`, picks a random starting seat with `rng`, deals one card at a time around `player_ids` in order. Every card is dealt. Hand sizes differ by at most 1. Returns a dict keyed by every player id.

### Errors (`bluff/engine/errors.py`)

```python
class ActionError(Exception):
    message: str
```

Every invalid action raises `ActionError` and leaves the match state completely unchanged (validate before mutating).

### Events (`bluff/engine/events.py`)

Frozen dataclasses. Every action returns `list[Event]` in the order things happened.

```python
@dataclass(frozen=True) class RoundStarted:   lead: str
@dataclass(frozen=True) class TurnStarted:    player: str
@dataclass(frozen=True) class Played:         player: str; card_ids: tuple[int, ...]; rank: Rank; is_call: bool
@dataclass(frozen=True) class Passed:         player: str; timed_out: bool
@dataclass(frozen=True) class LastCards:      player: str
@dataclass(frozen=True) class Challenged:     challenger: str; placer: str; cards: tuple[Card, ...]; success: bool
@dataclass(frozen=True) class PileTaken:      player: str; cards: tuple[Card, ...]
@dataclass(frozen=True) class PileSetAside:   count: int
@dataclass(frozen=True) class RoundEnded:     reason: Literal["challenge", "all_passed"]
@dataclass(frozen=True) class PlayerFinished: player: str; place: int
@dataclass(frozen=True) class PlayerLeft:     player: str
@dataclass(frozen=True) class MatchEnded:     ranking: tuple[Standing, ...]

Event = RoundStarted | TurnStarted | Played | Passed | LastCards | Challenged | PileTaken | PileSetAside | RoundEnded | PlayerFinished | PlayerLeft | MatchEnded
```

- `Played.rank` is the round rank (the claim). `len(card_ids)` is the claimed count.
- `Challenged.cards` are the revealed cards of the latest play only. `success=True` means the play was false.
- `PileTaken.cards` is the whole pile in play order (first card played first). This is what pile review shows.

### Match (`bluff/engine/match.py`)

```python
@dataclass(frozen=True)
class Play:
    player: str
    card_ids: tuple[int, ...]

@dataclass
class Stats:
    successful_challenges: int = 0
    caught_bluffing: int = 0
    bluffs_got_away: int = 0

@dataclass(frozen=True)
class Standing:
    player: str
    result: Literal["placed", "unplaced", "leaver"]
    place: int | None

class Match:
    @classmethod
    def new(cls, player_ids: list[str], rng: random.Random | None = None) -> tuple["Match", list[Event]]
    @classmethod
    def from_hands(cls, player_ids: list[str], hands: dict[str, list[Card]], lead: str, rng: random.Random | None = None) -> tuple["Match", list[Event]]

    def call_play(self, player: str, card_ids: list[int], rank: Rank) -> list[Event]
    def play(self, player: str, card_ids: list[int]) -> list[Event]
    def pass_(self, player: str) -> list[Event]
    def challenge(self, player: str) -> list[Event]
    def leave(self, player: str) -> list[Event]
    def timeout(self, player: str) -> list[Event]

    seats: list[str]
    starting_player_count: int
    podium_size: int
    hands: dict[str, list[Card]]
    cards: dict[int, Card]
    round_rank: Rank | None
    pile: list[Play]
    lead: str | None
    turn: str | None
    challenge_right: str | None
    last_placer: str | None
    consecutive_passes: int
    pending: str | None
    finished: list[str]
    leavers: list[str]
    stats: dict[str, Stats]
    is_over: bool
    def ranking(self) -> list[Standing]
```

Construction:
- `new` raises `ValueError` unless 3–12 unique player ids. It deals with `deal`, then picks the first lead at random with `rng`.
- `from_hands` is for tests and skips dealing. It accepts any hand sizes (including 1 card) and any player count ≥ 2 for test convenience, but `podium_size` still follows `len(player_ids)` (3 → 1, 4 → 2, 5–12 → 3; 2 → 1).
- Both return the initial events `[RoundStarted(lead), TurnStarted(lead)]`.
- `seats` is the turn order; "to the left" means the next index, wrapping around.
- `cards` maps every card id in the match to its `Card`.

State meanings:
- `round_rank` is `None` until the lead calls.
- `pile` is the current round's plays in order. Empty at round start.
- `last_placer` is the player of the latest play, or `None`.
- `challenge_right` is the player who may challenge the latest play now, or `None` (no play yet, or the turn is back with the last placer).
- `pending` is a player whose last cards have not survived yet, or `None`.
- `finished` is in finishing order; index 0 is 1st place.
- `leavers` is in leave order.
- `turn` is `None` only when `is_over`.

Action rules (all raise `ActionError` when violated; all raise `ActionError("match is over")` once `is_over`):
- Turn actions (`call_play`, `play`, `pass_`, `challenge`, `timeout`) require `player == turn`.
- `call_play`: only when `pile` is empty and `player == lead`. At least one card, all ids in the player's hand, no duplicate ids. `rank` must be a `Rank` (Jokers are impossible to call by type; reject anything not a `Rank`). Sets `round_rank`.
- `play`: only when `pile` is non-empty. At least one card, in hand, no duplicates. Claims `round_rank`.
- `pass_`: never allowed while `pile` is empty (the lead's opening play).
- `challenge`: only when `challenge_right == player`.
- `timeout`: if `pile` is empty, the lead plays one random non-joker card from their hand and calls its own rank (if the hand is only jokers, play one joker and call a random rank). Otherwise it is a pass with `Passed(timed_out=True)`.
- `leave`: any time, by any player who is neither finished nor already a leaver. Not turn-bound.

Round flow:
- After a play, `challenge_right` and `turn` go to the next active player to the left of the placer.
- A pass moves the turn and the challenge right to the next active player. A pass by the challenge-right holder moves the right on.
- When every other active player has passed since the latest play, the turn returns to `last_placer` with `challenge_right = None`. They may play (continuing the round) or pass. If they pass, the round ends with reason `all_passed` and the pile is set aside.
- If the turn would return to a `last_placer` who is pending (0 cards) or who has left, the round ends at once with `all_passed` and the pile is set aside.
- Challenge: reveal the latest play. Any card that is neither the round rank nor a joker means success: the placer takes the whole pile. Otherwise the challenger takes it. The round always ends with reason `challenge`.
- If a challenge succeeds against a placer who has left, the pile is set aside instead (no one takes it).
- Next lead: the next active player to the left of the previous lead (the previous lead themself is never re-chosen unless they are the only option, which cannot happen while the match continues).

Last cards:
- A play that empties the placer's hand emits `LastCards(player)` and sets `pending`.
- The pending player finishes when someone plays on top, when the round ends by `all_passed`, or when a challenge against them fails. On success they take the pile and `pending` clears.
- Finishing emits `PlayerFinished(player, place)` with place = `len(finished)` after appending.

Active player: in the match, not finished, not a leaver, not pending. A pending player is not given turns but still counts as holding cards for the match-end check.

Match end (checked after every finish and every leave):
- Ends when `len(finished) >= podium_size`, or when fewer than 2 players are still holding cards (not finished, not leavers; a pending player counts as holding).
- On end: `is_over = True`, `turn = None`, `challenge_right = None`, emit `MatchEnded(tuple(ranking()))`. No further `RoundStarted`/`TurnStarted`.
- `ranking()`: finished players as `placed` with place 1..k in finishing order, then everyone else still in the match as `unplaced` with `place=None` (in seat order), then leavers as `leaver` with `place=None`, most recent leaver first, earliest leaver last. Valid before the match ends too.
- A pending player at match end is ranked unplaced.

Leaving:
- Emits `PlayerLeft`, appends to `leavers`, sets the leaver's hand aside (hand becomes empty). Cards already in the pile stay there.
- If the leaver held the turn, the turn passes to the next active player as if they had passed, without emitting `Passed`. If the leaver was the lead before any play, the next active player to the left becomes lead.
- If the leaver was pending, `pending` clears and they are a leaver, not finished.

Stats (`stats` has an entry for every seat from the start):
- `successful_challenges`: +1 to the challenger when a challenge succeeds.
- `caught_bluffing`: +1 to the placer when a challenge against them succeeds.
- `bluffs_got_away`: +1 to the placer of a false play when it becomes unchallengeable: another play lands on top of it (including the same player playing again after everyone passed), or the pile is set aside with it as the latest play. Counted once per play.

Event ordering for a turn, as a guide: the action's own event (`Played`/`Passed`/`Challenged`), then `PlayerFinished`, `PileTaken`/`PileSetAside`, `RoundEnded`, then either `MatchEnded` or `RoundStarted` + `TurnStarted`. Within one round, a turn change emits `TurnStarted(next)`. Tests should assert on presence and relative order of key events, not on exact full lists, unless the order above is unambiguous.

## Messages/log

- [main] Phase 1 kicked off. Interfaces above are binding. Raise questions here tagged with your task ID; do not change the interface on your own.
- [main] Decisions made by main that the docs leave open: timeout by a lead holding only jokers plays one joker and calls a random rank; a successful challenge against a leaver's play sets the pile aside; a finished player cannot `leave` (server handles their exit).
- [P1-TESTS] Started writing `tests/engine/` from House_rules + Interfaces. Helpers in `tests/engine/engine_helpers.py` and `tests/engine/conftest.py`.
- [P1-ENGINE] Interpretations where the interface is silent: (1) when the lead leaves before any play, the engine emits `RoundStarted(new_lead)` then `TurnStarted(new_lead)` (lead changed, so a fresh round start), not just `TurnStarted`. (2) A leave by the turn holder counts toward `consecutive_passes` like a pass. (3) On a play that empties the hand while a previous player is pending, order is `Played`, `LastCards`, `PlayerFinished(previous)`, then `MatchEnded` or `TurnStarted`. (4) When the match ends mid-round (a finish on a play-on-top), the pile and round fields are left as they were; no `RoundEnded` is emitted. (5) `from_hands` raises `ValueError` for empty hands, duplicate card ids, hands not matching `player_ids`, or a lead not in `player_ids`. (6) Set-aside cards are tracked in a private `Match._set_aside` list (not part of the interface).
- [P1-ENGINE] Engine ready: `src/bluff/engine/` (cards, errors, events, match, `__init__` re-exports). Randomised smoke run of 1000 full matches across 3/4/5/9/12 players passed (conservation, termination, ranking, invalid actions leave state unchanged). `uv run pytest`: 221 passed.
- [P1-TESTS] Suite written: 10 test files in `tests/engine/` (321 tests incl. parametrized). `uv run pytest -q` against the ready engine: 321 passed. One test bug found and fixed in my own suite; no suspected engine bugs. Note: suite tolerates engine interpretations (1)-(6) above; `assert_match_ended` asserts `MatchEnded` is the last event and no `RoundStarted`/`TurnStarted` is emitted in the ending action.
- [main] P1-INTEGRATE: reviewed match.py against House_rules, `uv run pytest` 321 passed, no comments in src or tests. Engine interpretations 1-6 from [P1-ENGINE] accepted. Phase 1 closed.

### Phase 2

- [main] Phase 2 kicked off on branch `implementation-p2`. Server interface above is binding. Decisions made by main where the docs are open: kick during a match is allowed only for a disconnected player and acts as a leave (Q18); rematch returns the room to the lobby rather than dealing at once; seq is tracked per connection; leaderboard and matches return `[]` until Phase 5; `skip_review` errors until Phase 4.
- [P2-SERVER] Interpretations where the Server interface is silent: (1) check order per action is field validation (`"invalid message"`), then `"not host"`, then phase, then target/engine. (2) Join check order: 404, `"match started"`, `"room full"`, bad nickname (422 `"invalid nickname"`), `"nickname taken"`; create returns 422 `"invalid nickname"`. (3) Kick in results returns `"not in lobby"`. (4) Kick during playing of a disconnected finished member is passed to engine `leave`, so the error is the engine's `"finished players cannot leave"`. (5) Non-JSON / non-object / missing-int-seq messages get `{"type":"error","seq":null,"message":"invalid message"}`; a non-string `type` gets `"invalid message"`. (6) `skip_review` errors `"nothing to review"` in every phase. (7) Host disconnecting with nobody else connected keeps the host. A reconnect counts as a new connection for "longest-connected" (connection start resets). (8) The idle clock for `sweep()` starts at room creation and restarts whenever the last connected member disconnects or is removed. (9) The leaver of a `leave` gets no snapshot, only the 1000 close. (10) `GET /api/rooms/{code}` for an unknown room echoes the upper-cased code. (11) Messages from a replaced, kicked or left socket are ignored. Outgoing messages go through a per-socket queue and writer task so ordering per socket matches the order room logic produced them. Delivery uses `loop.call_soon_threadsafe` on the socket's own loop because Starlette's TestClient runs each WebSocket on its own event-loop thread (a plain `put_nowait` from another socket's loop caused intermittent hangs in tests).
- [P2-SERVER] Ready: `src/bluff/server/{__init__,app,rooms,snapshots}.py`, `bluff.main()` runs uvicorn per the interface. `uv run pytest`: 491 passed (321 engine + 170 tests/server), stable over 3 runs. Smoke script with TestClient (full random 4-player matches over 60 seeds in one process, hand privacy and token checks on every snapshot, kick lobby/playing, leave, rematch, duplicate/stale seq, invalid token 4001, replace 4000, host transfer, sweep) passes; real uvicorn run checked for REST, 1000 and 4001 closes. No comments or docstrings.
- [P2-TESTS] Suite written in `tests/server/`: `conftest.py`, `server_helpers.py`, `test_rest.py`, `test_ws_connect.py`, `test_ws_protocol.py`, `test_ws_lobby.py`, `test_ws_match.py`, `test_privacy.py`, `test_sweep.py` (170 tests incl. parametrized). Receives use a timed read on the TestClient socket so a missing message fails instead of hanging; "no message" is checked with a 0.25 s quiet window plus seq sentinels. `uv run pytest`: 491 passed (321 engine + 170 server), stable over 3 runs. No suspected server bugs. One test bug found and fixed in my own suite (seq-reset test disconnected the host, which correctly moved host away).
- [P2-TESTS] Assumptions where the interface is open (tests written to tolerate or to match these): (1) REST join does not necessarily broadcast; tests do all joins before connecting sockets. (2) `start` sends `turn_toast` to the first lead (from `Match.new`'s initial `TurnStarted`); asserted. (3) `settings` with an int outside {15,30,60} or a non-int gets `"invalid message"`; asserted. (4) Kick in results: any `error`, message not asserted (server sends `"not in lobby"`). (5) Turn actions in results: `"not playing"` or `"match is over"` accepted. (6) A `pass` entry in `claim_log` has `call: false`; asserted. (7) Missing or non-string `type`: `"invalid message"` or `"unknown action"` accepted. (8) Host disconnecting with nobody else connected: host not asserted. (9) Sweep boundary: kept at 1799 s idle, deleted at 1801 s; exactly 1800 not tested. (10) Leaver of `leave` may receive messages before the 1000 close, but no `error`.
- [main] P2-INTEGRATE: reviewed `rooms.py`, `snapshots.py`, `app.py` against the Server interface. `uv run pytest`: 491 passed (321 engine + 170 server). Live check with `uv run bluff` on a real uvicorn: health, create (nickname trimmed), lower-case code lookup and case-insensitive nickname clash all correct. No comments or docstrings. Interpretations [P2-SERVER] 1-11 and [P2-TESTS] assumptions 1-10 accepted. Known limit until Phase 4: with no turn timer, a disconnected turn holder stalls the match until they return or the host kicks them. Phase 2 closed.
- [P2-SERVER] Late fix after the ready note: `app.py` delivery now schedules every outgoing message with `call_soon_threadsafe` on the receiving socket's own loop (TestClient runs each socket on its own thread; the earlier direct `put_nowait` hung my smoke run intermittently, about 1 in 10 seeds). Re-verified: `uv run pytest` 491 passed x3, smoke 60 seeds in one process OK. Main may want to re-glance `app.py` since P2-INTEGRATE may predate this change.

### Phase 3

- [main] Phase 3 kicked off on branch `implementation-p3`. P3-SETUP done: `web/` scaffolded (Vite 8, React 19, TypeScript 7, Tailwind v4 via `@tailwindcss/vite`, vitest, `@playwright/test` 1.65 with cached Chromium), dev proxy for `/api` and `/ws`, `web/src/protocol.ts` written. Web interface above is binding. Decisions: routing without a router library, room kept in `?room=CODE`, reveal and pile review messages ignored until Phase 4.
- [main] `web/vite.config.ts`: the dev proxy target port now comes from the `BLUFF_PORT` env var (default 8000), the same variable `uv run bluff` reads, so e2e can run backend and Vite with one `BLUFF_PORT`. Vitest only collects `src/**/*.test.ts(x)`, so `web/e2e/` stays Playwright-only.
- [P3-GAME] First version of `web/src/game/GameScreen.tsx` exists: `export function GameScreen(props: GameScreenProps): JSX.Element` and `export type GameScreenProps` exactly as specified (named exports, `JSX` from `react`). Import with `import { GameScreen } from './game/GameScreen'`. Root element carries `data-testid="screen-game"`, so the App should not add another `screen-game` wrapper.
- [P3-CORE] In progress: `session.ts`, `api.ts`, `useRoom.ts`, `App.tsx`, `screens/{Home,Lobby,Results,Leaderboard,format}.tsx`, `components/{ErrorToast,StatusBanner,Button,copy}` written; App imports the real `GameScreen` with no extra `screen-game` wrapper. Build and vitest green. Live check next.
- [P3-E2E] Started. Writing `web/playwright.config.ts` and `web/e2e/**` from the Web interface. Config starts `uv run bluff` (cwd repo root) and `npm run dev` on 127.0.0.1:5190, both with `BLUFF_PORT=8010` (uses main's env-configurable proxy, so no vite.config change needed). Chromium project with the Pixel 7 descriptor, `workers: 1`. Will run once `[P3-CORE]` and `[P3-GAME]` log "ready".
- [P3-GAME] Ready. Files: `web/src/game/{GameScreen,OpponentsStrip,Pile,ClaimLog,Hand,ActionBar,TurnToast}.tsx`, `logic.ts`, `logic.test.ts` (31 tests). `npm run build` passes, `npm test` 62 passed (5 files), `oxlint src/game` clean, no comments. Checked in a throwaway Playwright harness at 390 and 360 px wide with 11 opponents and a 54-card hand: no horizontal overflow, call/play/challenge/leave send the right actions, lifted ids clear after send, toast gone after 6 s. Interpretations: (1) Lifting appends the lowest unselected id of the stack; `card_ids` are sent in lift order. (2) Stack badge is the total in hand ("K ×3"); the suits line shows only cards not lifted; a fully lifted stack is dimmed and tapping it does nothing. (3) Claim text: "Ravi: 3 Kings (call)", "Asha: pass", "(timed out)" appended when set; a play with no round rank (cannot happen) shows "N cards". Unknown player id falls back to the id. (4) Call/Play/Pass/Challenge buttons are rendered only when they apply (not disabled); Call and Play also need at least 1 lifted card. Clear (`btn-clear`) appears only while cards are lifted. (5) Call opens a modal with 13 `rank-option`s; `btn-confirm-call` is disabled until a rank is picked; Cancel closes it. Confirm dialogs close themselves if their action stops applying. (6) Leave: confirmation for an active or pending seat; plain Leave for finished, leaver or no seat. (7) Turn toast: shown when `turnToast` changes after mount, and also on mount when `turnToast > 0` and it is your turn (the first lead's `turn_toast` arrives before the playing snapshot, so the screen mounts after it). Visible 5 s, fades over 1 s, removed at 6 s. (8) Selection is pruned on every new hand, so a card that leaves and later returns (pile taken) is not re-lifted. (9) Opponent chip extras: "turn" text plus a ring, "can challenge", "offline" (not shown for leavers), "🏁 1st", pulsing "Last cards!", dimmed "left". A turn line ("Your turn" / "Ravi's turn") sits under the pile. (10) The claim log sidebar is fixed on the right below the 48 px header row so `btn-claim-log` stays clickable to close it; it also has its own Close button.
- [P3-CORE] Ready. Files: `web/src/{App.tsx,api.ts,session.ts,useRoom.ts}`, `web/src/screens/{Home,Lobby,Results,Leaderboard}.tsx`, `web/src/screens/format.ts`, `web/src/components/{ErrorToast,StatusBanner,Button}.tsx`, `web/src/components/copy.ts`, tests `web/src/{session,useRoom,api}.test.ts`, `web/src/screens/format.test.ts` (31 tests). `npm run build` and `npm test` (62 incl. game) green; oxlint clean on my files. Live Playwright check against `uv run bluff` + Vite (BLUFF_PORT=8765, port 5180, Pixel 7 contexts): inline REST errors, `?room=` prefill, 4 joins, host-only controls, timer sync, kick (seat forgotten, URL cleared, notice; double-tap gave a "no such player" error toast), reload reconnect in lobby/game/results, disconnected marker, second tab -> "Opened in another tab" + Reconnect, start, game-screen Leave returns home, Results ranking, Rematch, Leave, Leaderboard empty state, server restart -> "Reconnecting…" then 4001 -> Home.
- [P3-CORE] Interpretations: (1) Reconnect after `replaced` remounts the room view (new hook instance via a React key), so `RoomConnection` keeps exactly the interface shape; the snapshot briefly shows "Connecting…". (2) The first socket opens on a `setTimeout(0)` so StrictMode's double effect never opens two sockets (which could self-replace with 4000). (3) After own `leave`, any close is treated as `left`; 4000/4001/4003 are classified first. (4) `kicked` and `invalid` return to Home with an inline notice ("You were removed from the room." / "That room or seat is no longer available."); the WS error toast does not survive the unmount. (5) `btn-leave-room` is used on both Lobby and Results; `ranking-row` and `member` carry `data-player-id`. (6) `status-banner` renders only for `reconnecting` and `replaced`; initial connect shows "Connecting…" in the screen body. (7) Copy uses `navigator.clipboard` in secure contexts and falls back to `execCommand('copy')` for plain-HTTP LAN URLs. (8) URL updates use `history.replaceState` (`/?room=CODE` on enter, `/` when gone). (9) REST 422 list-style details show the first `msg`; network failure shows "could not reach the server".
- [P3-E2E] Ready. Files: `web/playwright.config.ts`, `web/e2e/support.ts`, `web/e2e/lobby.spec.ts`, `web/e2e/match.spec.ts`. Config starts `uv run bluff` and `npm run dev` on 127.0.0.1:5190 with `BLUFF_PORT=8010`; Chromium with the Pixel 7 descriptor, `workers: 1`. 5 tests: (1) lobby timer sync, kick to Home (seat and URL cleared, stays Home after reload), host leave moves host; (2) REST errors inline on Home ("nickname taken", "room not found") and the error toast "need 3 to 12 players" for a Start from a stale lobby (the host's incoming socket messages are held with `page.routeWebSocket` while a member leaves, then released); (3) 4 players join by share link and code, play a full match to Results, then Rematch returns all to the Lobby; (4) reload mid-match reconnects to the same seat, hand and pile, then plays to the end; (5) Leave mid-match with confirmation goes Home, others see "left", the match ends with the leaver ranked. Every move checks the turn toast (including the first lead), pile count on every screen, round rank badge, claim log text, selection cleared, and no error toast; the loop fails with a table dump after 20 s with no turn or 600 moves. `npx playwright test`: 5 passed, 3 runs in a row (4.4 min, 5.0 min, 4.5 min). No app bugs found. Test fixes from my own misreading: the claim-log sidebar covers the action bar on a phone, so the test opens it only to read and then closes it; the non-host timer text is "Turn timer30 s", so I match on digits rather than word boundaries.
- [main] P3-INTEGRATE: `uv run pytest` 491 passed; in `web/`: `npm run build` ok, `npm test` 62 passed, oxlint clean, no comments, `npx playwright test` 5 passed (4.2 min, Pixel 7, full 4-player matches). Interpretations from [P3-CORE], [P3-GAME] and [P3-E2E] accepted. Noted for Phase 4: no test id for host marker or turn holder; e2e infers them. Phase 3 closed.

### Phase 4

- [main] Phase 4 kicked off on branch `implementation-p4`. Phase 4 interface above is binding. Decisions where the docs are open: one ticker task (every 0.2 s) drives all room deadlines through `RoomManager.tick()` instead of one task per room, so tests stay deterministic with a fake clock; the reveal also runs when the challenge ends the match, then Results; no review if the match is over or the taker is not connected; the claim log stays visible until the pause ends; after a pause the new lead gets a full turn timer; the turn timer keeps running for a disconnected turn holder (Q17).
- [P4-SERVER] Started. Interpretations where the Phase 4 interface is silent: (1) Chained deadlines: when a deadline fires in `tick()`, the next deadline is based on the deadline that fired, not on `now`. Review stage deadline = reveal deadline + `review_seconds`; turn deadline after pause end = pause-end deadline + T; turn deadline after a timeout = expired deadline + T. So advancing a fake clock by exactly 3.0 gives a review `ends_in` of 10.0, but advancing by 3.5 gives 9.5, and one big clock jump can run several timeouts in one `tick()`. Actions and `skip_review` use `clock()` at the time of the action as the base. (2) Only one deadline is live per room at a time: the pause deadline while paused, else the turn deadline. (3) If the challenge ended the match, the reveal stage still runs (phase `playing`, `is_over` true, `turn_ends_in` null), then phase becomes `results`; no review. During this final reveal, `call_play`/`play`/`pass`/`challenge` get `"wait for the next round"`; `leave` and `kick` remove the member from the room without an engine `leave` (the engine would say `"match is over"`). (4) Reviewer leaves, is kicked or disconnects during the review stage: the pause ends in the same update (claim log cleared, `turn_toast` to the turn holder, turn timer starts from `now`), and only one round of snapshots goes out. A reviewer replaced by a new socket (4000) is still connected, so the review continues and the new socket's snapshot carries `review_cards`. (5) `pile_review` is not re-sent on reconnect; the snapshot carries it. (6) If the taker is not connected when the reveal ends, the pause ends at the reveal deadline. (7) `ends_in` / `turn_ends_in` use `round(max(0, deadline - now), 1)` with `now` read once per update (the tick's `now` for tick-driven snapshots).
- [P4-GAME] Ready. Files: `web/src/game/{GameScreen,OpponentsStrip}.tsx` changed, new `web/src/game/{Pause,Countdown}.tsx` and `web/src/game/useElapsed.ts`, `logic.ts` and `logic.test.ts` extended (42 game tests, fixtures now carry `turn_ends_in` and `pause`). `GameScreenProps` unchanged. `npm run build` ok, `npm test` 73 passed (5 files), `npx oxlint src/game` clean, no comments. Checked in a throwaway Playwright harness with fake snapshots at 360 and 390 px: reveal success / truth / set aside, review as reviewer (40 cards, scrolls) and as other, turn countdown on your turn and on an opponent's; no horizontal overflow, no console errors, two taps on the review send one `skip_review`, lifting cards and Leave work during the reveal. Interpretations: (1) Countdowns restart from the snapshot's `ends_in` / `turn_ends_in` whenever a new `match` object arrives (every snapshot), tick every 250 ms, show `Math.ceil(value - elapsed)` whole seconds, stop at 0 ("0s" stays shown until the next snapshot). (2) The reveal overlay is a panel fixed under the header covering the opponents strip and pile (max 60% of the screen height, scrolls); the hand, Clear, Leave and the claim log stay usable below it. It is not tappable. (3) The reviewer overlay is full screen (z above everything), `role="button"`, shows "Your pile review", the card count, the cards and "Tap anywhere to skip" (then "Skipping…"); it hides Leave while it is up. (4) Skip guard: one `skip_review` per pause, keyed on stage, reviewer, challenger, placer and revealed card ids, so a fresh snapshot of the same review (new `ends_in`) does not allow a second send; the guard clears when `pause` becomes null. (5) `pause-countdown` is inside the reveal overlay, the reviewer overlay and the banner (only one is rendered at a time). Red is used only for `turn-countdown` below 5 s, not for pause countdowns. (6) The banner shows only when `pause.kind == "review"`, `reviewer` is not you and not null; it sits in the page flow under the header. Names everywhere use nicknames, also for yourself (e.g. "Ravi takes the pile" when you are Ravi). (7) Reveal text: verdict (`reveal-verdict`), "Ravi challenged Asha", the cards, then `reveal-taker`. (8) `turn-countdown` shows only when `turn_ends_in` is non-null, `pause` is null and the match is not over; `data-turn` on chips and `my-status` is "true" or "false". (9) While paused, `availableActions` returns no Call/Play/Pass/Challenge (Leave unchanged); open Call/Challenge dialogs close themselves as before.
- [P4-SERVER-TESTS] Progress: new `tests/server/test_pause.py`, `test_turn_timer.py`, `test_reconnect_edges.py`; `server_helpers.py` gains `Harness.tick()` (calls `manager.tick()` and hands the outbox to `bluff.server.app.deliver`), `advance()`, `settle()` (drives a pause by tick or `skip_review`), `set_timer()`, `rig()` (replaces `room.match` right after `start` with `Match.from_hands`, same seats, same lead, so the lead's deadline still applies), `until_view()`, `pause_of()`. `run_match` now settles every pause (alternating skip and timeout). Updated for intended Phase 4 changes: `test_ws_match.py` challenge tests (pile_review after the reveal, claim log kept, no turn_toast at challenge time), `test_ws_lobby.py` exact match keys (+`turn_ends_in`, `pause`), `test_privacy.py` (ignores `pause.reveal` cards, which are public, and checks `review_cards` only in the reviewer's snapshot). Assumptions: (1) Tests tolerate the background ticker firing a due deadline before the test's own `tick()`; either way the messages are delivered once. (2) `pile_review` comes before the review-stage snapshot (one-off events first). (3) A reconnect or socket replacement sends no `turn_toast`. (4) Reviewer disconnect/leave may push one or more snapshots; tests wait until a snapshot with `pause: null` (aligned with [P4-SERVER] (4)). (5) A kick of the reviewer during review is unreachable (kick needs a disconnected member, and disconnect already ends the review), so it is tested as disconnect then kick. (6) Exact `ends_in` / `turn_ends_in` values are asserted only after exact fake-clock steps (consistent with [P4-SERVER] (1) chained deadlines).
- [P4-SERVER] Ready. Files: `src/bluff/server/rooms.py` (new `Pause`, room pause/timer state, `RoomManager.tick()`, `reveal_seconds`/`review_seconds`, one `threading.Lock` around `create_room`, `join_room`, `room_info`, `connect`, `disconnect`, `handle`, `sweep`, `tick`; internal code never calls a locked method), `snapshots.py` (`turn_ends_in`, `pause`), `app.py` (ticker task every 0.2 s next to the sweep task; `deliver` runs outside the lock). `src/bluff/__init__.py` unchanged. More interpretations: (8) `Room.snapshot(player_id, now=None)` and `build_snapshot(room, recipient, now)` take `now`; `get_room` stays unlocked (internal helper; tests may read `manager.rooms` directly). (9) A timeout that raises `ActionError` (should not happen) just clears the deadline. (10) Kick, leave or disconnect during a pause never sends `turn_toast` from engine events; the single toast comes at pause end. Verified: `uv run pytest` 552 passed (321 engine + server incl. the test agent's new files), twice. Smoke (scratchpad, TestClient, fake clock, 60 random 4-player matches, timer 15 on even seeds, off on odd): 60/60 reached results, 3879 challenges, 3874 reviews (1895 skipped by the reviewer, the rest by `tick()`), 1103 timeouts with `timed_out: true` on the logged entry, 793 `"wait for the next round"` rejections, `"nothing to review"` for non-reviewers, `review_cards` only in the reviewer's snapshot and equal to `pile_review`, no `pile_review` or `turn_toast` at challenge time, hand privacy on every snapshot. A direct manager script (300 seeds) checked reviewer disconnect (614) and reviewer leave (600) end the pause at once with the claim log cleared and a fresh turn deadline. Live `BLUFF_PORT=8791 uv run bluff` with turn_timer 15: the ticker made the first lead time out after 15.1 s (a timed-out call of 1 card, next turn at 14.9 s).
- [main] [P4-SERVER] interpretations 1-10 accepted, including chained deadlines (the next deadline counts from the one that fired) and leave/kick during a match-ending reveal only removing the member. P4-SERVER and P4-GAME done; P4-E2E starting.
- [P4-SERVER-TESTS] Ready. Files: `tests/server/server_helpers.py`, `test_privacy.py`, `test_ws_lobby.py`, `test_ws_match.py` (updated), `test_pause.py`, `test_turn_timer.py`, `test_reconnect_edges.py` (new). 231 server tests (was 170). `uv run pytest`: 552 passed (321 engine + 231 server), 3 runs in a row, about 56 s each, no hangs. No suspected server bugs. Server interpretations [P4-SERVER] (1)-(10) are consistent with the suite.
- [P4-E2E] Started. Move loop in `web/e2e/support.ts` now finds the turn holder from `my-status[data-turn]` (no more probing stacks for Call), waits while any page shows `reveal`, `pile-review` or `review-banner`, taps `pile-review` (about 90%) or waits it out (about 10%), and checks every page shows the pause with an empty pile and no turn actions after each challenge. New `web/e2e/pause.spec.ts`. Config test timeout raised to 480 s (pauses add about 4 s per challenge to a full match).
- [P4-E2E] Interface conflict, for main to decide: the task asked for "the pile taker reloads during `pile-review` and sees it again", but the binding rule "the review stage also ends at once if the reviewer disconnects" means a reload ends the review for everyone (repro: 3 players, lead calls, next player challenges, taker presses F5 while `pile-review` is up: after the reload the review is gone and the others' `review-banner` disappears at once). The server does what the interface says, so this is not logged as a bug. The test instead checks (a) the taker opening the room in a second tab during the review (old socket replaced, 4000) sees `pile-review` again with the same `review-card`s and a countdown not reset, others keep the banner; (b) a reload during the review ends it at once for everyone, the claim log clears and the reloaded taker leads. If main wants a reload to keep the review (e.g. a short grace before ending it), that is a server change; the test would then flip (b).
- [P4-E2E] Ready. Files: `web/e2e/support.ts` (move loop rewritten around `my-status[data-turn]` and the pause; new helpers `pageState`, `settlePauses`, `tapReview`, `turnHolder`, `expectTurnOn`, `callCards`, `playCards`, `challengeAs`, `cardIds`, `countdownSeconds`, `expectNoTurnActions`, `expectClaimsCount`, `startWithTimer`; table dump now shows turn, pause, countdowns and claim count), new `web/e2e/pause.spec.ts` (4 tests), `web/playwright.config.ts` (test timeout 480 s). `lobby.spec.ts` and `match.spec.ts` unchanged. 9 tests: the 5 Phase 3 tests now play through reveals and reviews; (6) a bluff caught and a truth challenge, checking for everyone `reveal` with `data-success`, `reveal-verdict`, "X challenged Y", `reveal-taker`, `reveal-card` ids equal to the lifted ids, no turn actions and the claim log kept during the pause, then `pile-review` with `review-card`s in play order (lead's call then the bluff) for the taker and `review-banner` for the others, a tap skips it, then claims (0), pile 0, the left-of-lead new lead and its turn toast; the second review is left to run out (measured 8 to 13 s); (7) timer 15: everyone sees one `turn-countdown` for the lead counting down and turning red below 5 s, the lead times out with "Name: 1 X (call) (timed out)", the follower with "Name: pass (timed out)", no `turn-countdown` during the reveal or review, the new lead gets a fresh countdown (at least 13 s); (8) new tab during the review sees it again, reload during the review ends it at once (see the interface-conflict note above); (9) timer 15, the turn holder goes offline, others see the chip offline with the countdown running, the pass times out, the match goes on, the player returns with the same hand and acts again. `npx playwright test`: 9 passed, 3 runs in a row (7.3 min, 6.6 min, 8.0 min). `npm run build` ok, `npx oxlint` clean, no comments. No app bugs found. The `[vite] ws proxy error: read ECONNRESET` lines during the reload tests are Vite logging a closed socket, not a failure.
- [main] On the [P4-E2E] conflict: the interface stands. A reviewer who disconnects (including a reload) ends the review at once; a second tab (4000 replace) keeps it. Test 8 as written matches this. Interpretations from [P4-SERVER-TESTS], [P4-GAME] and [P4-E2E] accepted.
- [main] P4-INTEGRATE: reviewed the server diff against the Phase 4 interface. `uv run pytest` 552 passed; in `web/`: `npm run build` ok, `npm test` 73 passed, oxlint clean, no comments, `npx playwright test` 9 passed. Phase 4 closed.

### Phase 5

- [main] Phase 5 kicked off on branch `implementation-p5`. Phase 5 interface above is binding. Decisions where the docs are open: a leaver's `avg_finish_value` is `podium_size + 2`, one below the unplaced players; a match is recorded when the engine emits `MatchEnded`, not after the reveal; an added `rank_order` column keeps history in the Results order; the database path comes from `BLUFF_DB`, default `data/bluff.db`.
- [P5-SERVER-TESTS] Started. Writing `tests/server/test_db.py`, `test_recording.py`, `test_stats_rest.py` against the Phase 5 interface. Will run once `src/bluff/server/db.py` lands.
- [P5-WEB] Done. `api.ts`: typed `getLeaderboard()` and `getMatches(limit?)` (`?limit=N` only when given; the screen calls it without a limit, so the server default of 20 applies). Leaderboard split into `screens/Leaderboard.tsx` (state and loading), `screens/LeaderboardView.tsx` (pure render of loading/error/ready) and `screens/leaderboardFormat.ts` (labels, error message, `loadLeaderboardData` with `Promise.all`); `ordinal` is reused from `format.ts`. Interpretations: standings `leaderboard-row` is a `<tr>` inside an `overflow-x-auto` wrapper; the end time uses `toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })` with the raw string as fallback for an unparsable date; the match line also says "N players"; a `placed` player with a null placement shows "unplaced" defensively; "Recent matches" heading and list are hidden when there are no matches. No testing-library/jsdom in the repo, so the view is tested with `react-dom/server` `renderToStaticMarkup` in the node environment. Tests 73 → 90; build and oxlint clean.
- [P5-SERVER] Ready. Files: new `src/bluff/server/db.py` (`PlayerResult`, `Database`, `iso_utc`), `rooms.py` (`RoomManager(..., db=None, wall_clock=time.time)` stores `db`/`wall_clock` and hands both to every `Room`; `Room.started_at = wall_clock()` at `start`; `Room.record_match()` called from `apply_events` on `MatchEnded`, which every engine path goes through: play, pass, challenge, timeout, leave, kick), `app.py` (default `Database(os.environ.get("BLUFF_DB", "data/bluff.db"))` closed in the lifespan; routes read `manager.db` per request; `limit: int = Query(20, ge=1, le=100)`), `__init__.py` exports `Database` and `PlayerResult`. `src/bluff/__init__.py` unchanged (relative default path already works). Interpretations: (1) Leaderboard order uses the rounded `average_finish` (the value returned), so two players showing the same average fall through to `matches_played` and `nickname_key`. (2) Recording is guarded per `Match` object (`Room.recorded`), so a match is written at most once even if `MatchEnded` were seen twice; a failed write is logged via `logger.exception` on `logging.getLogger("bluff")` and not retried. (3) A seat whose nickname is missing from `seat_names` falls back to the player id (cannot happen in practice). (4) `Database(path)` creates parent folders for plain paths (not `":memory:"` or `file:` URIs); `matches(limit)` clamps a negative limit to 0 (the route never passes one). (5) `record_match` uses `INSERT ... ON CONFLICT(nickname_key) DO UPDATE SET nickname = excluded.nickname` then a `SELECT id`, all in one transaction (`with conn:`), so a failure rolls back the whole match. Verified: `uv run pytest` 613 passed (incl. the test agent's `test_db.py`, `test_recording.py`, `test_stats_rest.py`). Smoke (scratchpad, fake clocks, temp file db in a nested new folder): 40 random 3-7 player matches with mixed-case nicknames, leaves and kicks (192 rows: 90 placed, 79 unplaced, 23 leavers), turn timer on half; row counts, leaderboard equal to an independent recomputation, history newest first with ids n..1, players in ranking order, latest casing shown, limit default 20 and 422 for 0/101/-1/x; a rigged truth challenge that ends the match is recorded during the reveal with `ended_at` = wall clock at the challenge; a closed database logs and the match still reaches results; `db=None` serves `[]`. Live: `BLUFF_PORT=8792 BLUFF_DB=<scratchpad>/live.db uv run bluff`, a 3-player WebSocket match ended by two leaves showed up in both routes (host unplaced 2.0, leavers 3.0, latest leaver first), clean shutdown; no `data/` created in the repo. No comments in the changed files.
- [main] [P5-SERVER] interpretations 1-5 and [P5-WEB] interpretations accepted. P5-SERVER and P5-WEB done; P5-E2E starting.
- [P5-SERVER-TESTS] Ready. New files: `tests/server/test_db.py` (24 tests: schema columns, `:memory:` and file reopen, parent folder, casefold merge with latest casing incl. `straße`, averages and 2-decimal rounding, wins, stat totals, every leaderboard tie-break, history order by `ended_at` then id, limit, `rank_order`, ISO UTC strings, raw table rows, concurrent writers), `test_recording.py` (17 tests over real WebSocket matches with a spy `Database` subclass and a fake wall clock: end by play, by challenge (recorded during the reveal, before results), by leaves, by kicks (4 players, podium 2), by timeout, random chaos matches for 3-6 players checked against `match.ranking()`, `match.stats`, seat order and the snapshot ranking; exactly once, rematch gives a second record, swept unfinished match never recorded, casing merge across rooms, `db=None`, a write raising `sqlite3.OperationalError` is logged on `bluff` and the game carries on), `test_stats_rest.py` (20 tests: both routes with and without a db, default limit 20, limit 1..100, 0/101/-1/abc/1.5 give 422, `create_app()` honours `BLUFF_DB`). No changes to `conftest.py` or `server_helpers.py`. `uv run pytest`: 613 passed (552 + 61), 3 runs in a row, about 74 s each. No suspected server bugs.
- [main] [P5-SERVER-TESTS] accepted. History shows each player's latest nickname casing, as the schema implies. P5-SERVER-TESTS done.
- [P5-E2E] Done. `web/playwright.config.ts`: the config module creates a fresh `mkdtemp` folder under `os.tmpdir()` (`bluff-e2e-XXXXXX`) once per run, keeps it in `BLUFF_E2E_DB_DIR` so worker processes reuse it instead of creating another, and passes `BLUFF_DB=<dir>/bluff.db` to the `uv run bluff` webServer; new `web/e2e/global-teardown.ts` removes the folder after the run. Nothing is written under the repo's `data/`. New `web/e2e/leaderboard.spec.ts` (one test, 4 players with per-run unique nicknames): opens the Leaderboard first and checks it shows `leaderboard-empty` or rows without the new nicknames (also via `/api/leaderboard` and `/api/matches`, remembering the latest match id); plays a full match with `setupRoom`/`playToEnd`; reads Results (`ranking-row` → player by `data-player-id`, place and result label); everyone taps Leave to Home; the host opens the Leaderboard and checks one `leaderboard-row[data-nickname]` per player with matches 1, wins 1 only for the winner, average finish (place, or podium+1 for unplaced) and stats equal to the API, rows in API order; `/api/matches` has exactly one new match, newest first, `player_count` 4, ISO UTC times, players in Results order with matching result/placement and stats equal to the leaderboard totals; the first `match-row[data-match-id]` is that match and its `match-player` rows follow Results order with the right `data-result` and 1st/2nd/unplaced labels; a fresh page shows the same. Results: full `npx playwright test` 10 passed (12.4 min, the 9 existing tests unchanged); the new test alone 3 more times, 3/3 passed (2.4 to 3.3 min each). `npm run build` and `npx oxlint` clean; no `data/` folder or `.db` file left in the repo, temp folders removed. `web/e2e/live-bots.mjs` not touched. No app change requested.
- [main] P5-INTEGRATE: reviewed the server diff against the Phase 5 interface. `uv run pytest` 613 passed; in `web/`: `npm run build` ok, `npm test` 90 passed, oxlint clean, no comments, `npx playwright test` 10 passed (P5-E2E run). No `data/` folder or `.db` file left in the repo. Phase 5 closed.

### Phase 6

- [main] Phase 6 kicked off on branch `implementation-p6`. Phase 6 interface above is binding. Decision where the docs are open: the Plan says Uvicorn listens on `127.0.0.1:8000`, but the script must also print a working LAN URL, so the server binds `0.0.0.0` by default (`BLUFF_HOST`); the tunnel still points at `127.0.0.1`.
- [P6-SERVER] Done. New `src/bluff/server/static.py` (`default_web_dist()`, `find_file()`, `cache_control()`, `register_static(app, web_dist)`); `app.py`: `create_app(manager=None, web_dist=None)` calls `register_static` after every API and WebSocket route, with `BLUFF_WEB_DIST` (default `web/dist`) when `web_dist` is None; the path is `Path(...).resolve()`d at `create_app` time. One `GET`/`HEAD` catch-all route (`include_in_schema=False`) uses `FileResponse`; no `StaticFiles` mount. `src/bluff/__init__.py` and `bluff.main()` unchanged. New `tests/server/test_static.py` (39 tests): `/`, `/?room=ABCD`, deep unknown paths, `/index.html`, asset and top-level file with content types and the three Cache-Control cases, HEAD, `/api`, `/api/`, `/api/x` JSON 404 (GET and HEAD), all API routes and a WebSocket snapshot with dist present, traversal via `%2e%2e`, `..%2F`, raw `/../` sent straight to the ASGI app, symlinks out (file, asset, directory) fall back to index while a symlink inside dist is served, missing dist and dist without `index.html` give 404 JSON with exactly one `bluff` warning, `index.html` checked per request, `BLUFF_WEB_DIST` honoured, relative path resolved at create time. Interpretations: (1) `/api` itself is treated like `/api/...` (404 JSON). (2) The warning is logged inside `create_app` (which uvicorn's factory calls at startup), not in the lifespan. (3) Side effect of the catch-all: `GET /api/rooms` and `GET /api/rooms/X/join` (POST-only routes) now answer 404 instead of 405, and a non-GET/HEAD method on a static path answers 405; no existing test depended on the old codes. (4) The server default host stays `127.0.0.1` in `bluff.main()`; `0.0.0.0` comes from `scripts/start.sh` (`BLUFF_HOST`), as the script interface says. Verified: `uv run pytest` 663 passed (includes the script-agent's tests present at the time); `npm run build`; live `BLUFF_PORT=8793 BLUFF_DB=<scratchpad>/live.db uv run bluff`: `/`, `/?room=ABCD`, `/lobby/deep` index with `no-cache`, `/assets/index-*.js` `text/javascript` with the immutable header, `/favicon.svg` with no Cache-Control, `/api/health` ok, `/api/nope` 404 JSON, `/%2e%2e/pyproject.toml` gives index, HEAD ok; clean shutdown; no `data/` or `.db` left in the repo. No comments in the changed files.
- [main] [P6-SERVER] interpretations 1-4 accepted. The `0.0.0.0` default lives in `scripts/start.sh` only; `bluff.main()` keeps `127.0.0.1`. P6-SERVER done.
- [P6-SCRIPT] Ready. Files: new `scripts/start.sh` (executable) and `tests/scripts/test_start_script.py` (11 tests; no `__init__.py`, matching `tests/server`). Interface addition: `BLUFF_TUNNEL_TIMEOUT` (seconds, default 60) shortens the wait for the tunnel URL; used by the tests. Interpretations: (1) `curl` is also required (used for the health check) and is checked in step 1 with a clear message. (2) Before starting the server the script checks that `127.0.0.1:$BLUFF_PORT` is not already accepting connections and exits 1 with `Port N is already in use.` (otherwise an older server could answer `/api/health` and be mistaken for the new one). (3) Server and tunnel each run in their own session via `setsid` (falls back to `set -m` where `setsid` is missing, e.g. macOS); shutdown sends TERM to the whole process group, waits up to 10 s, then KILL, then reaps. Ctrl+C from the terminal therefore reaches only the script, which stops both trees. (4) The temp folder is `mktemp -d "${TMPDIR:-/tmp}/bluff-start.XXXXXX"`, removed on any exit (EXIT trap). (5) URL parsing takes the first `https://<sub>.trycloudflare.com` in the log, ignoring `https://api.trycloudflare.com`. (6) Unavailable reasons: `tunnel disabled`, `cloudflared not found`, `cloudflared exited`, `no tunnel URL after N s`; on timeout the tunnel process is stopped. (7) The five banner lines go to stdout; progress and errors go to stderr; npm output goes to stderr. Uvicorn's own access log also writes to stdout. (8) A process started with SIGINT already ignored (e.g. a non-interactive `cmd &`) cannot trap INT; use TERM there. In a terminal Ctrl+C works. Tests (fake `cloudflared` in `tmp_path`, free random port, `BLUFF_DB`/`TMPDIR` in `tmp_path`, an env marker to find every descendant via `/proc`): banner lines and labels, the exact cloudflared arguments, `/api/health` on the printed Local URL, run from another cwd; SIGTERM and SIGINT give exit 0 with no marked process left, port free, temp folder gone; `BLUFF_NO_TUNNEL=1`; missing binary; tunnel exiting at startup; tunnel with no URL (timeout 2 s, fake stopped); tunnel killed later prints `Tunnel stopped; LAN URL still works.` once and the server keeps serving; server killed later gives exit 1 and the tunnel stopped; port taken and an invalid port give exit 1 with no tunnel started; missing `uv` gives exit 1. Verified: `bash -n` ok, `shellcheck` (via `uvx --from shellcheck-py`) clean, `uv run pytest tests/scripts` 11 passed in about 15 s, full `uv run pytest` 663 passed (with P6-SERVER's current files). Real run `BLUFF_NO_TUNNEL=1 BLUFF_PORT=18778 scripts/start.sh` with the real `npm run build`: banner printed, `/` answered 200 text/html, `/api/health` 200, TERM gave a clean shutdown and a free port. The real cloudflared was not started. No `data/` folder or `.db` file left in the repo.
- [main] [P6-SCRIPT] interpretations 1-7 and the `BLUFF_TUNNEL_TIMEOUT` addition accepted. P6-SCRIPT done.
- [main] P6-INTEGRATE: `uv run pytest` 663 passed (twice); in `web/`: `npm run build` ok, oxlint clean; no comments in the new files. Live: `BLUFF_PORT=8795 BLUFF_SKIP_BUILD=1 scripts/start.sh` with the real cloudflared printed a `*.trycloudflare.com` App URL, the LAN URL and the Local URL; through the tunnel `/` and `/?room=ABCD` served the app (200 text/html), `/api/health` and `/api/leaderboard` answered 200, and a room created over REST connected over `wss://` and received its lobby snapshot; the LAN URL answered 200. TERM stopped the server and the tunnel, freed the port and removed the temp folder. README written. Still for the owner: the two-phone check from the Plan (one on Wi-Fi, one on mobile data). Phase 6 closed.
- [main] Owner ran the Plan's Phase 6 check on a phone: everything works.
