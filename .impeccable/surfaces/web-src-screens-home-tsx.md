---
version: 1
slug: "web-src-screens-home-tsx"
primary_target: "web/src/screens/Home.tsx"
related_targets: ["web/src/screens/Lobby.tsx"]
---

# Home and Lobby

Mode: Operate. Scope: the Home screen and the Lobby screen, extending the Card Stock world that the Game screen established. Results and Leaderboard come later.

Audience and job: a friend in the private group on their own phone in portrait. Most arrive by tapping the host's share link, so the room code is already known and Join is the lead action; the host creates a room once per session. In the Lobby everyone watches the seats fill up while the host shares the code, sets the turn timer and starts.

Constraints: behaviour, glossary copy, error strings and data-testids unchanged. The Leaderboard link stays on Home. The host's turn timer becomes Off / 15 s / 30 s / 60 s tap chips (radio semantics); e2e helpers are updated to match.

## Direction contract

THESIS: The entrance to the table is printed on the same card stock as the table: Home is a name card and a room ticket, the Lobby is a score pad whose numbered lines fill as friends sit down. It refuses the grey centred web form and the generic avatar list.

OWN-WORLD: Stock ground under the navy diamond lattice; pip red only on Join, Start and the act of playing; navy for the room code slots, the minimum rule and focus. Index face for the room code, line numbers, counts and timer values; Work Sans for every word. Inputs are stock with ink hairlines; the code is four face-white card slots.

STORY: A friend opens the link, sees the room code already set in four card slots, checks their nickname and taps the red Join. The host types a nickname and taps Create room. In the Lobby they see numbered lines fill with names, a navy rule under line 3 marking the minimum, the code and Copy link on top, and the host picks a timer chip and taps Start.

FIRST VIEWPORT: Home: a "Bluff" wordmark in the index face, a stock panel holding Nickname, the room code as four card slots, a full-width red Join; under an "or" rule, a secondary Create room; a quiet Leaderboard link at the foot. Lobby: top bar with Leave at left and the room code at right; a share strip with the link and Copy link; the 12-line score pad (filled lines carry nickname, host tab, you, kick, offline note; empty lines are ruled blanks); bottom panel with the Turn timer chips and the full-width red Start, or the waiting line for non-hosts.

FORM: Score pad roster, position 7 on the ordered list (the dealt lead), seed: seed:cf7d5a54c2f5f324; signature move: the score pad, whose numbered ruled lines fill in as players join and whose navy minimum rule under line 3 turns Start live.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
