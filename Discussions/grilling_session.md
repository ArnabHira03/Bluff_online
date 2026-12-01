# Bluff: Grilling Session

Every question from the planning session, with the decision taken.

## Round 1: Platform and networking

**Q1 - How phones on other networks reach your server**
Your server runs on this laptop, behind your home router and probably behind your ISP's NAT, which is very common in India. A phone on mobile data or someone else's Wi‑Fi can't connect to it directly. The options:
- (a) Tailscale, a private mesh VPN. Every phone installs the Tailscale app and joins your network. It's secure, free, and needs no router changes, but each player must install it.
- (b) Cloudflare Tunnel. The laptop runs `cloudflared` and gets a public HTTPS/WSS URL. Players install nothing extra. You'd need a domain for a stable URL; the quick tunnels without one get a random URL on every start.
- (c) Port forwarding plus dynamic DNS. This often fails under ISP NAT, and it exposes your machine.
- (d) ngrok. Similar to (b), but the free tier has limits.

> **Decision:** (b) Cloudflare Tunnel.

**Q2 - Who the users are**
Is this for you and friends or family, so a few known people playing occasionally, rather than something for the public?

> **Decision:** Friends only.

**Q3 - Server uptime**
Is it fine if the server only exists while your laptop is on and you've started it, so nobody can play when it's off?

> **Decision:** Yes. The server is online only while the laptop is on and running it.

**Q4 - Realtime transport**
Should the client and server talk over WebSockets, which push live updates both ways, rather than REST polling?

> **Decision:** Hybrid REST + WebSocket. The split was decided in Q57.

**Q5 - Mobile platforms**
Do you need Android only, or Android and iOS? iOS needs a Mac and an Apple developer account for anything beyond short-lived sideloads.

> **Decision:** A browser-based game, so the phone's OS doesn't matter.

## Round 1b: Stack and rule gaps

**Q6 - Server language**
Should the server stay in Python, as the uv skeleton already sets up, using FastAPI with WebSockets (served by uvicorn) and the game rules as a pure Python module?

> **Decision:**
> - Backend: Python + FastAPI
> - Communication: REST + native WebSockets
> - Persistent database: SQLite
> - Active game state: in-memory Python objects
> - ASGI server: Uvicorn
> - Frontend: React
> - Styling: Tailwind CSS
> - Testing: pytest + HTTPX

**Q7 - Who enforces the rules**
Should the server alone own the game state? That means each phone only ever receives its own hand and public information like pile size, card counts and claims, and the server checks every action.

> **Decision:** Yes. Server-authoritative: only the server owns the game state.

**Q8 - Rule gap: does a challenge end the round?**
The rules don't say. My reading is that after any challenge the round ends, the pile goes to the loser, and the next lead is the player left of the previous lead, as the "Next round" section says.

> **Decision:** Yes. A challenge always ends the round.

**Q9 - Rule gap: the assumptions your doc lists as unconfirmed**
Do you accept all five as written? They are: 3 decks for 9–12 players; 2 jokers per deck with a minimum of 3 players; "Joker" can't be the named rank; the first lead is chosen at random; and if the new lead has finished, the next active player to the left leads.

> **Decision:** Yes, all five accepted.

**Q10 - Rule gap: maximum cards per play**
Should a single play be capped? With 3 decks a rank has 12 real cards plus 6 jokers.

> **Decision:** No cap on a single play.

**Q11 - Rule gap: a finished player during the "everyone passes" loop**
Say a player's last cards survived, so they've finished, and then everyone else passes. The turn would go back to them, but they have no cards. Should the round just end at that point, with the pile discarded?

> **Decision:** If a player plays their last cards and every other player passes, the round ends there, the pile is set aside, and that player finishes. The player also finishes if another player plays cards on top of their last cards.

**Q12 - Rule gap: what a challenge turn allows**
Is challenging the whole turn, so you can't challenge and then also play cards in the same turn?

> **Decision:** Yes. A challenge is the whole turn, since it ends the round (Q8).

## Round 2: Features

**Q13 - Player identity**
How does a player identify themselves?
- (a) Nickname only. The browser stores a random player token so it can rejoin.
- (b) Lightweight accounts with a username and password, stored in SQLite.
- (c) Nickname, plus an optional "claim" with a password later.

> **Decision:** Nicknames only.

**Q14 - Rooms and lobby**
A player creates a room and gets a short code (e.g. `KX7Q`) plus a shareable link. Friends join with the code, and the creator is host and presses Start. Should the server also support several rooms running at once?

> **Decision:** Yes. Room code plus link, creator is host, multiple rooms at once.

**Q15 - Host controls**
Can the host kick players from the lobby, choose a turn timer, and start a rematch with the same group afterwards?

> **Decision:** Yes to all three.

**Q16 - Turn timer**
What happens when a player doesn't act in time?
- (a) No timer.
- (b) Optional timer set by the host. A timeout counts as a Pass, and for a lead it plays one random card claiming a random rank.
- (c) A fixed timer.

> **Decision:** Optional timer. A timeout counts as a pass. For a lead, a timeout plays one random card and claims that card's own rank.

**Q17 - Disconnects**
If someone's browser drops mid-game, should the game keep their seat and let them reconnect automatically using the stored token, pausing their turn or running out their timer meanwhile?

> **Decision:** Yes.

**Q18 - Leaving mid-game for good**
If a player quits, or the host removes a player who's gone, what happens to their cards?
- (a) The cards are set aside out of the game, and the player is ranked last among the leavers.
- (b) The cards are dealt out to the remaining players.
- (c) The game ends.

> **Decision:** (a).

**Q19 - What players can see during a round**
Should every player see each player's card count, the pile size, the round's rank, and a running log of claims ("Ravi: 3 Kings", "Asha: pass"), but never the cards themselves?

> **Decision:** Yes. The claim log changes after the round finishes (see Q27).

**Q20 - Revealing a challenge**
When there's a challenge, should every player see the revealed cards, with a short animation showing who takes the pile?

> **Decision:** Everyone sees only the challenged cards, not the whole pile. The pile taker also sees the whole pile of that round, in a separate layout (see Q40 and Q43).

**Q21 - Social features**
Should there be in-room text chat and quick emoji reactions?

> **Decision:** No social features. A "call" feature is needed for announcing the rank (see Q28).

**Q22 - What goes in SQLite**
Active games live in memory, so what does SQLite store?
- (a) Players and finished match results (rankings), giving a leaderboard and history.
- (b) (a), plus full move-by-move replays.
- (c) Nothing yet.

> **Decision:** (a).

**Q23 - Spectators**
Can people join a game in progress to watch it, seeing public information only?

> **Decision:** Not for now.

**Q24 - Serving the frontend**
Should FastAPI also serve the built React files, so the app and the API share one origin, run through one tunnel and need no CORS setup? In development you'd use Vite's proxy instead.

> **Decision:** Separate React and FastAPI servers during development. FastAPI serves the built React files in production.

**Q25 - Tunnel type**
Cloudflare offers a quick tunnel (free, no domain, but a new random `*.trycloudflare.com` URL every time it starts, which you'd share each session) or a named tunnel (a stable URL, but you need a domain on Cloudflare). Which do you want?

> **Decision:** Quick tunnel, plus a startup script that prints the URL and room link.

**Q26 - Layout priority**
Should the UI be designed for phones first, in portrait, with a hand of up to roughly 54 cards that you can scroll or fan?

> **Decision:** Build for mobile only for now.

## Round 3: Application and game flow

**Q27 - Clarifying Q19, the claim log**
When you say "the running log must change after the round finishes", which do you mean?
- (a) The log clears at the end of each round and shows only the current round.
- (b) The current round is shown in full, and earlier rounds collapse into a one-line summary each, such as "Round 3: Kings, Ravi took 14 cards".
- (c) Something else.

> **Decision:** (a). The claim log clears at the end of each round.

**Q28 - Clarifying Q21, the "call" feature**
Is the "call" the on-screen control the lead uses to announce the rank (pick cards, pick "Kings", press Play)? Or do you mean something audible, such as a voice or sound announcing "three Kings!" to everyone?

> **Decision:** The call is an on-screen control, available only to the lead of the round. The lead picks cards and uses the call to announce the rank. The rank is shown on screen and in the claim log, with the number of cards played. The server counts the cards itself, for every player's play.

**Q29 - Is the count part of the claim?**
Everyone can see how many cards were placed, so the server could fill in the count automatically ("Ravi plays **3** Kings") and only the rank would ever be bluffed. Should you be unable to lie about the count?

> **Decision:** Yes. The count always equals the cards placed. The server counts them and shows the count in the claim log.

**Q30 - Screen flow**
Should the app have these screens? Home (enter a nickname, then Create room / Join with code) → Lobby (player list, host settings, Start) → Game → Results (rankings, Rematch / Leave). There would also be a Leaderboard/History screen reachable from Home.

> **Decision:** Yes.

**Q31 - Lobby rules**
A game needs at least 3 players to start and allows at most 12. Joining is closed once the game starts, apart from reconnecting to your own seat. Nicknames must be unique within a room. Is that right?

> **Decision:** Yes.

**Q32 - Matching nicknames across games**
Your stats are tied to your nickname. Should "Ravi" and "ravi" count as the same player on the leaderboard? With no passwords, anyone could type your nickname and add to your stats. Is that acceptable for a friends-only game?

> **Decision:** Yes. Case-insensitive, impersonation risk accepted.

**Q33 - Leaderboard contents**
Which stats should it show?
- (a) Games played, wins (1st place) and average finishing position.
- (b) (a), plus successful challenges and bluffs caught.
- (c) Just match history.

> **Decision:** (a) and (b). Refined in Q53.

**Q34 - Game screen layout on a portrait phone**
Should the screen be arranged like this?
- Top: the opponents as a horizontal row of chips (nickname, card count, a turn indicator, a "can challenge" marker, a disconnected badge).
- Middle: the pile (face-down stack, card count, the round's rank) and the claim log.
- Bottom: your hand, sorted by rank and scrollable, which you tap to select cards. Action buttons sit below it: Play / Pass / Challenge.

> **Decision:** Discussed in detail in Q46–Q52.

**Q35 - Showing whose turn it is and who can challenge**
Should the current player and the challenge-right holder be highlighted for everyone, with the Challenge button shown only to the holder?

> **Decision:** Yes.

**Q36 - Confirming actions**
Selecting cards and pressing Play sends the move immediately with no undo, and Challenge asks "Are you sure?" first. Is that how it should work?

> **Decision:** Yes.

**Q37 - Your-turn alerts**
Should the phone vibrate and play a short sound when it becomes your turn or you get the right to challenge, with a mute toggle?

> **Decision:** Show a temporary "Your turn now" message that fades after 5–8 seconds.

**Q38 - When the host leaves or disconnects**
Should the host role pass automatically to the next player in the lobby or game?

> **Decision:** Yes. It goes to the longest-connected remaining player.

**Q39 - End of the game**
When only one player still holds cards, the game ends immediately. The Results screen then shows the full ranking, and leavers appear at the bottom. Is that right?

> **Decision:** No. The match ends once the top places are filled: 1st and 2nd for 4 players, 1st, 2nd and 3rd for more than 4. Finalised in Q41.

**Q40 - What the pile-taker sees**
You said you'd explain the separate layout for the player who takes the pile. Should that wait for the in-match discussion, and in the meantime should the taken cards simply merge into their hand, highlighted as new?

> **Decision:** Every hand is shown as stacks in rank order. After a challenge, the pile taker gets a pile review of about 10 seconds. Only they see that round's pile, in the order the cards were played. Tapping the screen skips it and starts the new round.

## Round 4: End of match, pile review, game screen

**Q41 - Clarifying Q39, when the match ends**
The rule depends on how many players there are. Which of these is right?
- 3 players: only 1st place counts, so the match ends when the first player finishes.
- 4 players: 1st and 2nd count.
- 5–12 players: 1st, 2nd and 3rd count.
- When the match ends, everyone still holding cards is ranked equal last, shown as "unplaced". Leavers sit below them.

> **Decision:** Yes, all four.

**Q42 - How unplaced players count in "average finish"**
Players left holding cards when the match ends don't get a placing. How should they count in the leaderboard's average finish?
- (a) They count as the position right after the last podium place: 2nd in a 3-player match, 3rd with 4 players, 4th with 5 or more.
- (b) They're left out of the average.

> **Decision:** (a).

**Q43 - What pile review shows**
Should the pile be shown grouped by play, in the order played? Each group would show the player, their claim and the actual cards, e.g. "Ravi · 2 Kings → K♠ 7♥", with false cards highlighted.

> **Decision:** No. Show only the cards, in the order they were played in the round.

**Q44 - What everyone else sees during pile review**
Should the other players see a banner like "Ravi is reviewing the pile · 8s" with a countdown? Should the next round start only when it ends or the taker taps to skip, with any turn timer paused in the meantime?

> **Decision:** Yes.

**Q45 - The reveal before pile review**
When a challenge happens, should everyone first see the challenged cards face up in the middle of the screen for about 3 seconds, with a verdict ("Bluff caught!" or "Truth!") and who takes the pile? Pile review for the taker would start after that.

> **Decision:** Yes.

**Q46 - How your hand is displayed**
Should it be one stack per rank in rank order (2 → A, with Jokers last)? Each stack would show the top card, a count badge (e.g. "K ×3") and its suits on the card face. A 54-card hand then fits as about 14 stacks in a scrollable row or two.

> **Decision:** Yes.

**Q47 - Selecting cards from a stack**
Tapping a stack selects one more card from it, and each selected card lifts out above the stacks. Tapping a lifted card puts it back. Does it matter which suit gets picked?

> **Decision:** Yes. Suit doesn't matter; tapping takes the next card. There is a Clear button.

**Q48 - How the call works**
When the lead has selected cards and taps Call, a grid of 13 rank buttons (2 … A, no Joker) opens. The lead picks one and confirms, which sends the cards and the round rank together as a single action. The server then posts "Ravi: 3 Kings" to the claim log. Is that the flow?

> **Decision:** Yes.

**Q49 - Where the round rank appears**
Should the round rank be shown as a large badge on the pile in the centre of the screen, e.g. "KINGS" and "Pile: 14", visible to everyone all round? Your hand would also highlight that rank's stack as a reminder.

> **Decision:** Yes, the badge on the pile. No highlight in the player's hand.

**Q50 - Opponents strip**
With up to 11 opponents, should they appear as a horizontal scrolling row of chips in turn order, starting from the player after you? Each chip would show the nickname, card count, a turn ring, a challenge-right marker, a disconnected badge, and a 🏁 once they've finished.

> **Decision:** Yes.

**Q51 - Claim log position**
Should the log sit under the pile, showing the latest 3 entries and expanding to show the full round when tapped?

> **Decision:** No. The claim log is a sidebar, opened and closed by a toggle button.

**Q52 - "Last cards" marker**
When a player plays their last cards and those cards haven't survived yet, should their chip show a pulsing "Last cards!" marker so people know a challenge decides whether they finish?

> **Decision:** Yes.

## Round 5: Stats, lifecycle, protocol, build order

**Q53 - The leaderboard's two challenge stats**
"Successful challenges" and "bluffs caught" describe the same event, since a challenge succeeds exactly when it catches a bluff. What should the second stat be instead?
- (a) Caught bluffing: how many times your play was successfully challenged.
- (b) Bluffs got away: false plays that were never challenged.
- (c) Both.

> **Decision:** (c). Successful challenges, caught bluffing, and bluffs got away.

**Q54 - Turn timer options**
What choices should the host get? Off / 15 s / 30 s / 60 s. The timer pauses during the reveal and pile review.

> **Decision:** Yes.

**Q55 - Leave button**
Should the game screen have a Leave button with an "Are you sure? Your cards will be set aside" confirmation? Leaving would make you a leaver, as decided in Q18.

> **Decision:** Yes.

**Q56 - Room lifetime**
When should a room be deleted? Remove it when everyone has left, or after 30 minutes with nobody connected. A server restart wipes all rooms, which is accepted. A finished match writes its results to SQLite immediately.

> **Decision:** Yes.

**Q57 - REST vs WebSocket split**
- REST handles one-off requests that happen outside a live room:
  - `POST /api/rooms` creates a room and returns the code and a player token.
  - `POST /api/rooms/{code}/join` takes a nickname and returns a player token.
  - `GET /api/rooms/{code}` checks that a room exists and whether it's joinable.
  - `GET /api/leaderboard` and `GET /api/matches` return stats and history.
  - `GET /api/health` reports whether the server is up.
- WebSocket (`/ws/rooms/{code}?token=…`) carries everything live:
  - Lobby actions: kick, settings, start, rematch.
  - Game actions: call+play, play, pass, challenge, skip review, leave.
  - Every push from the server.

> **Decision:** Yes.

**Q58 - What the server pushes**
After every event, should the server send each player a full personalised snapshot (their hand plus all public state), rather than sending only the changes, plus separate one-off events (`reveal`, `pile_review`, `turn_toast`, `error`) for the animations?

> **Decision:** Yes.

**Q59 - Handling invalid actions**
Should the server reject anything invalid (not your turn, cards you don't hold, a challenge without the right) with an `error` message, leave the game state unchanged, and have the client show it as a brief toast? Should every action carry a sequence number so double-taps can't play twice?

> **Decision:** Yes to both.

**Q60 - Visual style**
Which look do you want?
- (a) A classic green card table with traditional cards.
- (b) Clean, modern and dark with flat, minimal cards.
- (c) Decide later during UI work.

> **Decision:** (c). Frontend design is for a later session. For now, build a simple structure to check playability.

**Q61 - Build order**
Should we build in these phases?
1. A pure Python rules engine with full pytest coverage.
2. Rooms and lobby over REST+WS, tested with HTTPX and the WebSocket test client.
3. The React game screen.
4. Reveal, pile review, timers and reconnects.
5. SQLite stats and leaderboard.
6. The startup script and quick tunnel.

> **Decision:** Yes.

## Round 6: Final confirmations

**C1 - Leavers among themselves**
The earliest leaver is ranked last.

> **Decision:** Yes.

**C2 - Podium size**
The podium is set by the starting player count, so leavers don't shrink it. The match also ends early if fewer than 2 players still hold cards.

> **Decision:** Yes.

**C3 - "Bluff got away"**
A false play counts once it can no longer be challenged: someone played on top of it, or the pile was set aside unrevealed.

> **Decision:** Yes.

**C4 - Share link**
The app builds the share link from the address it was opened on, so remote players get the tunnel URL and Wi‑Fi players the LAN URL.

> **Decision:** Yes.

**C5 - Your-turn alert**
Only the fading "Your turn now" message, with no vibration or sound.

> **Decision:** Yes.

**C6 - JavaScript or TypeScript for React**

> **Decision:** TypeScript.
