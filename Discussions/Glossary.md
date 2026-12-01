# Bluff: Glossary

Use these names everywhere: docs, code, UI text and discussions.

## Setup and connection
- **Server**: the FastAPI app running on the owner's laptop. It holds all game state and checks every action.
- **Server-authoritative**: only the server knows every card. A client gets its own hand plus public info.
- **Quick tunnel**: a Cloudflare tunnel that gives the server a temporary public URL. The URL changes on every start.
- **Startup script**: starts the server and the quick tunnel, then prints the URL and room link.
- **Client**: the React + TypeScript web app in a phone's browser.
- **Share link**: a room's join link, built from the address the client was opened on (tunnel URL or LAN URL).
- **Snapshot**: the full state one player is allowed to see (their hand plus public info). The server sends it after every event.
- **Event**: a one-off server message for a moment on screen: `reveal`, `pile_review`, `turn_toast`, `error`.
- **Sequence number**: a number on every client action so a double-tap is not applied twice.

## People and rooms
- **Nickname**: a player's name. No password. Matched without regard to upper or lower case for stats.
- **Player token**: a random ID the browser stores so the player can rejoin their seat.
- **Room**: one group of players playing together. Several rooms can run at once. Deleted when everyone leaves or after 30 minutes with nobody connected.
- **Room code**: a short code (e.g. `KX7Q`) used to join a room. Also shared as a link.
- **Host**: the player who controls the room. It starts as the creator and passes to the longest-connected player if they leave.
- **Lobby**: the room's waiting screen before a match. Needs 3–12 players. Closed once the match starts.
- **Seat**: a player's place in the turn order. It is held while they are disconnected.
- **Kick**: the host removes a player from the lobby.

## Match structure
- **Match**: one full game, from dealing to results.
- **Round**: from the lead's first play until the round ends, by a challenge or by everyone passing.
- **Lead**: the player who starts a round. They must play and they make the call.
- **Turn**: one player's chance to act.
- **Active player**: a player who still has cards and is in the match.
- **Finished player**: a player whose last cards survived. They are skipped from then on.
- **Podium**: the places that count, set by the starting player count. 3 players: 1st. 4 players: 1st and 2nd. 5–12 players: 1st to 3rd. The match ends when the podium is full, or when fewer than 2 players still hold cards.
- **Unplaced**: players still holding cards when the match ends. They are ranked equal, below the podium.
- **Leaver**: a player who quit the match for good. Their cards are set aside. Ranked below unplaced players; the earliest leaver is last.

## Cards
- **Hand**: a player's own cards. Only that player sees it.
- **Rank stack**: one stack per rank in the hand, in order 2 to A, Jokers last, with a count badge (e.g. "K ×3").
- **Rank**: a card value (2 to Ace). Jokers have no rank.
- **Joker**: a wild card that counts as the round rank.
- **Pile**: the face-down cards played in the current round.
- **Set aside**: removed from the match without being revealed.

## Actions
- **Call**: the lead's on-screen control for announcing the round rank. Only the lead has it. Call and play are sent as one action.
- **Round rank**: the rank named in the call. It applies to the whole round.
- **Play**: placing one or more cards face down, claiming the round rank. No limit on the number of cards.
- **Claim**: what a play says: the player, the number of cards and the round rank. The server counts the cards itself. The count can never be a bluff.
- **Pass**: playing nothing on your turn.
- **Challenge**: saying the latest play is false. It is the whole turn and it ends the round. Needs a confirmation tap.
- **Challenge right**: who may challenge right now. It starts with the player after the last placer and moves on when they pass.
- **Reveal**: everyone sees the challenged cards only, for about 3 seconds, with the verdict and the pile taker.
- **Pile taker**: the player who loses a challenge and takes the whole pile.
- **Leave**: quitting the match for good, after a confirmation. The player becomes a leaver.

## Screens and UI
- **Home**: enter a nickname, then create or join a room. Links to the leaderboard.
- **Lobby screen**: player list, host settings, Start.
- **Game screen**: the screen where the match is played.
- **Opponents strip**: a scrolling row of chips at the top, in turn order from the next player. Each chip shows nickname, card count, turn ring, challenge-right marker, disconnected badge, 🏁 when finished, and the last cards marker.
- **Round rank badge**: a large badge on the pile showing the round rank and the pile count. The hand is not highlighted.
- **Claim log**: a sidebar listing this round's claims and passes, opened and closed by a toggle button. It clears when the round ends.
- **Pile review**: about 10 seconds after the reveal. Only the pile taker sees the round's pile, as cards in the order they were played, without names or claims. Tap to skip. Others see "X is reviewing the pile" with a countdown.
- **Turn toast**: a "Your turn now" message that fades after 5–8 seconds.
- **Last cards marker**: a pulsing "Last cards!" on a player who played their last cards before those cards have survived.
- **Disconnected badge**: a marker on a player whose connection dropped.
- **Error toast**: a short message when the server rejects an action.
- **Results**: the final ranking at the end of a match, with Rematch and Leave.
- **Rematch**: start a new match with the same room.
- **Leaderboard**: stats per nickname: matches played, wins, average finish, successful challenges, caught bluffing, bluffs got away.

## Stats
- **Win**: finishing 1st.
- **Average finish**: mean placing. An unplaced player counts as the place right after the podium.
- **Successful challenge**: you challenged and the play was false.
- **Caught bluffing**: your false play was successfully challenged.
- **Bluff got away**: your false play can no longer be challenged, because someone played on top of it or the pile was set aside unrevealed.

## Timers
- **Turn timer**: an optional limit per turn, set by the host: Off, 15 s, 30 s or 60 s. Off by default. Paused during the reveal and pile review.
- **Timeout**: the timer ran out. It counts as a pass. For a lead, one random card is played and its true rank is called.
