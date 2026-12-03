# Product

## Platform

web

## Users
A small private group of friends, known to the owner, who play Bluff together now and then. Each player joins from their own phone's browser, usually from a different place: on mobile data or home Wi‑Fi, often on a voice or video call, sometimes in silence. There are no accounts and no strangers; a nickname is the whole identity.

## Product Purpose
Bluff lets the group play the house version of the bluffing card game (Discussions/House_rules.md) remotely, with the server dealing, hiding every hand and enforcing every rule, so nobody has to trust anyone else's cards or memory. Success is a match that runs from lobby to results with no rule disputes and no confusion about whose turn it is or what just happened, and a leaderboard the group wants to come back to.

## Positioning
This is the group's own table, not a public game service: their house rules (jokers wild, the challenge right, last cards that must survive, the podium by player count), their nicknames, their running stats on who bluffs and who gets caught. Because players are mostly apart, the screen carries the moments that would happen across a physical table: the claim, the pass, the challenge, the reveal, who takes the pile.

## Operating Context
- The server runs only while the owner's laptop is on and `scripts/start.sh` is running. Remote players reach it through a Cloudflare quick tunnel whose URL changes every start; players on the same Wi‑Fi use the LAN URL.
- A match starts by sharing a room code or link. The host sets the turn timer, kicks players from the lobby and starts rematches.
- Players are mostly remote, so the game cannot rely on out-loud table talk to signal turns, claims or reveals; the turn toast, opponents strip, claim log, reveal and pile review do that work.
- Connections drop; seats are held and players rejoin automatically.

## Capabilities and Constraints
- Mobile-only portrait layout for now; desktop is not a target.
- 3 to 12 players, 1 to 3 decks plus jokers; hands can be very large, shown as rank stacks.
- Server-authoritative: a client only ever has its own hand plus public information.
- Screens: Home, Lobby, Game, Results, Leaderboard, as named in Discussions/Glossary.md. The glossary's names are binding in UI text.
- No chat, emoji reactions, spectators, accounts or replays.
- Stack: React + TypeScript + Tailwind CSS (Vite) client, FastAPI + SQLite server.
- The current UI is a deliberately plain playability build; its visual design is still undecided and was explicitly deferred to a later session.

## Brand Commitments
- Name: Bluff.
- Voice: plain and clear. Short, neutral words; the game speaks only when it has something to say. No trash talk and no mock drama.
- Terminology follows Discussions/Glossary.md exactly.

## Evidence on Hand
- Rules: Discussions/House_rules.md. Glossary: Discussions/Glossary.md. Decisions: Discussions/grilling_session.md and Discussions/Plan.md.
- Real stats come from the SQLite leaderboard. There are no testimonials, screenshots or usage numbers, and none should be invented.

## Product Principles
1. Always obvious whose turn it is, who holds the challenge right, and what the latest claim was, without the voice call.
2. Never leak a hidden card; nothing on screen implies more than the server has revealed.
3. Every action is one or two thumbs-only taps on a phone, with confirmation only where the rules make an action final (challenge, leave).
4. The reveal is the moment of the match; give it room, then get out of the way.
5. Say less. Plain words, glossary terms, no filler.
