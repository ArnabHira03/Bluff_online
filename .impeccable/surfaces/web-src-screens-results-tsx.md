---
version: 1
slug: "web-src-screens-results-tsx"
primary_target: "web/src/screens/Results.tsx"
related_targets: ["web/src/screens/LeaderboardView.tsx","web/src/screens/Leaderboard.tsx"]
---

# Results and Leaderboard

Mode: Operate. Scope: the Results screen and the Leaderboard screen (LeaderboardView and its Leaderboard loader), extending the Card Stock world of the Game, Home and Lobby screens.

Audience and job: the same friends on their phones in portrait. Results is seen once per match by every player at the moment it ends: who placed where, then the host taps Rematch or anyone leaves. The Leaderboard is opened from Home between sessions to settle who is best and look back at recent matches.

Constraints: behaviour, glossary copy (Placed, Unplaced, Leaver, podium, average finish, the six stat names), error strings and data-testids unchanged. Standings keep the API order. One scroll on the Leaderboard: Standings, then Recent matches. Tests that read markup are updated to the new layout.

## Direction contract

THESIS: The match ends with the hand laid down: every player is dealt out as a card in finishing order, the podium face-up, the rest set aside. The Leaderboard is the same deck kept over many nights, each nickname led by its rank card. It refuses the grey results table and the trophy-and-confetti winner screen.

OWN-WORLD: Stock ground under the navy lattice; podium places are face-white portrait cards with the place in the index face as the corner index; unplaced players are dim stock lines; leavers sit on a navy card back. Pip red only on Rematch and on 1st's corner index; navy for the podium rule and rank cards beyond the podium. Every count, place and stat in the index face with tabular figures; every word Work Sans.

STORY: The match ends and each player sees the podium cards dealt face-up left to right, 1st first, finds their own name marked (you), reads unplaced and leavers below, and the host taps the red Rematch while others wait or Leave. Later, from Home, a friend opens the Leaderboard, reads rank cards with wins large, the other stats underneath, then scrolls to recent matches, each a row of mini place cards.

FIRST VIEWPORT: Results: heading "Results" with the player count; a row of up to three face-up podium cards (portrait 5:7, place index top-left, nickname on the face, 1st's index in red), then a ruled list of unplaced lines (dim) and leaver lines (small card back); a bottom panel with the full-width red Rematch for the host or the waiting line, and a secondary Leave. Leaderboard: top bar with Back at left and "Leaderboard" heading; standings rows each led by a small rank card, nickname, wins as the large index figure, matches played, and a second line of average finish, successful challenges, caught bluffing, bluffs got away; then Recent matches.

FORM: Finishing hand, position 7 on the ordered list (the dealt lead), seed: seed:01db46f798a273bf; signature move: the podium dealt face-up in finishing order with a staggered drop, unplaced and leavers set aside below it.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
