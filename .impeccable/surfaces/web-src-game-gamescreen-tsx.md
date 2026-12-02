---
version: 1
slug: "web-src-game-gamescreen-tsx"
primary_target: "web/src/game/GameScreen.tsx"
related_targets: ["web/src/game"]
---

# Game screen

Mode: Operate. Scope: the Game screen and its overlays (call sheet, confirm sheets, reveal, pile review, review banner, claim log, turn toast). The first surface of a new world; Home, Lobby, Results and Leaderboard adopt it later.

Audience and job: a friend in a private group, on their own phone in portrait, mostly remote and often on a call. They must see whose turn it is, who holds the challenge right and the latest claim at a glance, then act with a thumb.

Constraints: behaviour, glossary copy and data-testids unchanged. Leave sits at the left of the top bar as a quiet exit control, confirmation unchanged.

## Direction contract

THESIS: The screen is printed like the deck itself: two inks on white card stock, the table seen as cards rather than a felt-green app or a grey form.

OWN-WORLD: White card stock ground under a faint navy diamond back pattern; inks are pip red, ink black and deck-back navy. Bricolage Grotesque condensed at heavy weight for corner indices, counts and the rank; Work Sans for every other word. Seats are small card-stock tiles; whose turn is a red index tab, the challenge right a navy tab. Buttons are stock tiles with ink edges; Play is red ink.

STORY: The player reads the round rank and pile, sees the red tab on whoever acts and the navy tab on the challenger, lifts cards from a hand of mini card faces and plays with one tap. A challenge flips the claimed cards face up and names who takes the pile.

FIRST VIEWPORT: Top bar: Leave at left, room code, Claims (n) at right. A three-column grid of seat tiles. Centre: the pile as a fan of face-down navy backs with a tuck-box label holding pile count over round rank, the latest claim beneath. Bottom: your panel, red-edged on your turn with the countdown tab, the lifted row, the hand as card faces with count ribbons, then Pass and Challenge over a full-width red Play in thumb reach.

FORM: Card stock, position 1 on the ordered list (the pick), seed: seed:ef842899cedb59c1. Signature interaction: the reveal flips the challenged cards from navy backs to faces at the pile, then the verdict sets in red or ink.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
