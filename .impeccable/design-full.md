---
name: Bluff
description: The group's own card table, printed in two inks on white card stock.
colors:
  stock: "#fbf8f2"
  face: "#ffffff"
  ink: "#16161a"
  mute: "#55555c"
  faint: "#8a8a90"
  pip: "#c8202f"
  pip-deep: "#8e1520"
  navy: "#23356b"
  navy-deep: "#182550"
  edge: "#16161a2e"
  dim: "#ecebe8"
typography:
  display:
    fontFamily: "Bricolage Grotesque, Work Sans, ui-sans-serif, sans-serif"
    fontSize: "52px"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.01em"
    fontFeature: "'tnum', 'lnum'"
    fontVariation: "'wdth' 80"
  headline:
    fontFamily: "Bricolage Grotesque, Work Sans, ui-sans-serif, sans-serif"
    fontSize: "34px"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.01em"
    fontFeature: "'tnum', 'lnum'"
    fontVariation: "'wdth' 80"
  numeral:
    fontFamily: "Bricolage Grotesque, Work Sans, ui-sans-serif, sans-serif"
    fontSize: "26px"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.01em"
    fontFeature: "'tnum', 'lnum'"
    fontVariation: "'wdth' 80"
  title:
    fontFamily: "Work Sans, ui-sans-serif, system-ui, sans-serif"
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "Work Sans, ui-sans-serif, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 500
    lineHeight: 1.4
  button:
    fontFamily: "Work Sans, ui-sans-serif, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.2
  label:
    fontFamily: "Work Sans, ui-sans-serif, system-ui, sans-serif"
    fontSize: "12px"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "0.06em"
rounded:
  tab: "4px"
  card-xs: "5px"
  stack: "6px"
  card-sm: "7px"
  tile: "8px"
  card-md: "9px"
  button: "10px"
  card-lg: "12px"
  panel: "16px"
spacing:
  hair: "4px"
  xs: "6px"
  sm: "8px"
  md: "10px"
  gutter: "12px"
  lg: "16px"
  sheet: "20px"
components:
  button-primary:
    backgroundColor: "{colors.pip}"
    textColor: "{colors.face}"
    typography: "{typography.button}"
    rounded: "{rounded.button}"
    padding: "0 16px"
    height: "56px"
    width: "100%"
  button-primary-active:
    backgroundColor: "{colors.pip-deep}"
  button-primary-disabled:
    backgroundColor: "{colors.faint}"
  button-secondary:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.button}"
    padding: "0 12px"
    height: "52px"
    width: "100%"
  button-danger:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.pip}"
    typography: "{typography.button}"
    rounded: "{rounded.button}"
    padding: "0 12px"
    height: "52px"
    width: "100%"
  button-quiet:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.tile}"
    padding: "0 12px"
    height: "44px"
  button-quiet-open:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.stock}"
  seat-tile:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.tile}"
    padding: "8px 10px 6px"
    height: "60px"
  seat-tile-challenge:
    backgroundColor: "{colors.navy}"
    textColor: "{colors.stock}"
  seat-tile-muted:
    backgroundColor: "{colors.dim}"
    textColor: "{colors.mute}"
  tab-turn:
    backgroundColor: "{colors.pip}"
    textColor: "{colors.face}"
    typography: "{typography.label}"
    rounded: "{rounded.tab}"
    padding: "0 7px"
    height: "20px"
  tab-challenge:
    backgroundColor: "{colors.navy}"
    textColor: "{colors.face}"
    typography: "{typography.label}"
    rounded: "{rounded.tab}"
    padding: "0 7px"
    height: "20px"
  hand-stack:
    backgroundColor: "{colors.face}"
    textColor: "{colors.ink}"
    rounded: "{rounded.stack}"
    height: "72px"
  card-face-sm:
    backgroundColor: "{colors.face}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card-sm}"
    width: "54px"
    height: "76px"
  card-face-md:
    backgroundColor: "{colors.face}"
    rounded: "{rounded.card-md}"
    width: "74px"
    height: "104px"
  card-face-lg:
    backgroundColor: "{colors.face}"
    rounded: "{rounded.card-lg}"
    width: "136px"
    height: "190px"
  sheet:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "{spacing.sheet}"
  player-panel:
    backgroundColor: "{colors.stock}"
    rounded: "{rounded.panel}"
    padding: "{spacing.gutter}"
  input-text:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.button}"
    padding: "0 14px"
    height: "48px"
    width: "100%"
  code-slot:
    backgroundColor: "{colors.face}"
    textColor: "{colors.navy}"
    rounded: "{rounded.card-sm}"
  share-strip:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.mute}"
    rounded: "{rounded.tile}"
    padding: "4px 4px 4px 12px"
  score-pad:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "10px 12px 4px"
  score-pad-line:
    textColor: "{colors.ink}"
    height: "44px"
  score-pad-line-offline:
    backgroundColor: "{colors.dim}"
    textColor: "{colors.mute}"
  tab-host:
    backgroundColor: "{colors.navy}"
    textColor: "{colors.face}"
    typography: "{typography.label}"
    rounded: "{rounded.tab}"
    padding: "0 7px"
    height: "20px"
  timer-chip:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.tile}"
    height: "44px"
  timer-chip-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.stock}"
  podium-card:
    backgroundColor: "{colors.face}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card-md}"
    width: "min(31.5%, 150px)"
  podium-card-first:
    backgroundColor: "{colors.face}"
    textColor: "{colors.pip}"
    rounded: "{rounded.card-md}"
    width: "min(37%, 180px)"
  podium-rule:
    backgroundColor: "{colors.navy}"
    height: "2px"
    width: "100%"
  set-aside-line:
    textColor: "{colors.mute}"
    height: "44px"
  set-aside-line-leaver:
    backgroundColor: "{colors.dim}"
    textColor: "{colors.mute}"
  set-aside-slot:
    textColor: "{colors.navy}"
    rounded: "{rounded.card-xs}"
    width: "22px"
    height: "30px"
  rank-card:
    backgroundColor: "{colors.face}"
    textColor: "{colors.ink}"
    rounded: "{rounded.stack}"
    width: "32px"
  rank-card-first-index:
    textColor: "{colors.pip}"
  rank-card-deep:
    backgroundColor: "{colors.face}"
    textColor: "{colors.navy}"
    rounded: "{rounded.stack}"
    width: "32px"
  place-card-mini:
    backgroundColor: "{colors.face}"
    textColor: "{colors.navy}"
    rounded: "{rounded.card-xs}"
    width: "28px"
  place-card-mini-first:
    backgroundColor: "{colors.face}"
    textColor: "{colors.pip}"
    rounded: "{rounded.card-xs}"
    width: "28px"
  unplaced-slot-mini:
    textColor: "{colors.navy}"
    rounded: "{rounded.card-xs}"
    width: "28px"
  leaver-card-mini:
    backgroundColor: "{colors.stock}"
    rounded: "{rounded.card-xs}"
    padding: "3px"
    width: "28px"
  leaderboard-panel:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "12px 12px 4px"
  standings-stat:
    textColor: "{colors.ink}"
  standings-stat-label:
    textColor: "{colors.mute}"
  state-panel:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.mute}"
    rounded: "{rounded.panel}"
    padding: "40px 16px"
---

# Design System: Bluff

## Overview

**Creative North Star: "Card Stock"**

The screen is printed like the deck itself: two inks, pip red and deck-back navy, plus ink black, on white card stock. The table is seen as cards, never as a felt-green casino app and never as a grey form. Every surface is a piece of stock: seat tiles, the pile's tuck-box label, the player panel, sheets. Card faces are the only pure white in the system, so a real card always reads brighter than the paper it sits on.

Density is phone-portrait and thumb-first. One column, 12px gutters, a seat grid at the top, the pile in the middle, and the player's own panel pinned to the bottom with the hand and actions in thumb reach. Type does two jobs and never swaps them: a heavy, condensed grotesque prints the numbers and ranks the way a card's corner index does, and a plain humanist sans carries every word.

Scope today: the Game screen and its overlays (call sheet, confirm sheets, reveal, pile review, review banner, claim log, turn toast), Home and the Lobby carry this world. Home is a name card and a room ticket of four card slots; the Lobby is a score pad whose numbered lines fill as friends sit down. Results and the Leaderboard now carry it too: Results lays the finished hand down, the placed players dealt face-up as podium cards over a navy rule with everyone else set aside below; the Leaderboard is the same deck kept over many nights, each nickname led by a small rank card.

**Key Characteristics:**
- White card stock ground under a faint navy diamond lattice.
- Two inks with fixed jobs: red for whose turn and the act of playing, navy for the challenge right and the deck back.
- Corner-index numerals (Bricolage Grotesque, 800, condensed to 80% width) for every count, rank, code and timer.
- Work Sans for every word.
- Index tabs, not badges: small uppercase tabs clipped to the top edge of the tile they mark.
- Depth from paper: hairline ink edges and short soft drop shadows, with stacked-card edges on multi-card stacks.
- The entrance is table stationery: the room code is dealt into four face-white card slots, and the roster is a numbered, ruled score pad.
- The end is a hand laid down: placed players as face-up podium cards in finishing order, unplaced and leavers set aside below, and every leaderboard name led by a rank card.

## Colors

Two printing inks and a black on warm white stock; nothing else is chromatic.

### Primary
- **Pip Red** (pip): the turn and the act. The turn tab and ring on whoever acts, the red edge on your panel on your turn, the Play/Call button, the Challenge outline, the verdict when a bluff is caught, red suits, jokers, "Last cards!" and the round rank on the tuck label. Also the countdown's urgent state. On Results and the Leaderboard pip marks 1st place on its corner index only (the 1st podium card, the 1st mini place card in Recent matches, the corner index of rank 1) and fills the Rematch button.
- **Pressed Pip** (pip-deep): the pressed state of the red button and the tint inside its red drop shadow. Never a resting fill.

### Secondary
- **Deck-Back Navy** (navy): the challenge right (navy seat tile, "can challenge" tab), the card back lattice and its frame, the tuck-box label border and pile count, the inner frame on sheets and the reveal, pause countdown chips, the review banner, focus rings and text selection, and the count ribbon on the stack that matches the round rank. On Home and the Lobby: the room code letters in the code slots with the dashed empty slot and the active-slot ring, the input focus border and caret, the score pad's margin rule and minimum rule with its "3 to start" note, the Host tab, and the Leaderboard text link. On Results and the Leaderboard: the 2px podium rule, the dashed unplaced slots (35%), the leaver's card back, rank cards from 4th down, and the place numbers on mini place cards below 1st.
- **Deep Navy** (navy-deep): the hairline edge of the navy seat tile, and the pressed state of a navy text link (Leaderboard).

### Neutral
- **Card Stock** (stock): the page ground, seat tiles, panels, sheets, secondary buttons. Warm, off-white, always slightly darker than a card face.
- **Card Face** (face): card faces and hand stacks only, plus white text and the countdown inset inside a red tab. The room code slots on Home are card faces and take this white for that reason, as do podium cards, rank cards and mini place cards.
- **Ink** (ink): all primary text, black suits, the default count ribbon on hand stacks, the quiet-button outline, and the scrim behind sheets (60%) and the reveal (80%). Also the 2px rule under the score pad heading, the timer chip outline and selected chip fill, the Copied state of Copy link, and the input stroke (ink at 30%, 1.5px).
- **Grey Ink** (mute): secondary text: "Room", seat notes, hints, Cancel, Leave, the challenger line on the reveal. On Home and the Lobby: placeholders, the "or" divider word, the share link, the "Room code" label, "(you)", offline notes, Kick, the start hint and the waiting line.
- **Faint Ink** (faint): the disabled fill of the primary button, the outline and text of a disabled secondary button (Create room), the numbers on empty score-pad lines, and the "/12" capacity beside the player count.
- **Card Edge** (edge): the translucent hairline that outlines every stock and face surface, and claim-log row dividers. Also the score-pad line dividers, the "or" rules on Home and the share link's underline.
- **Set-Aside Grey** (dim): seat tiles for players who are offline, finished or gone, and score-pad lines for offline members. On Results the set-aside lines for leavers.

### Named Rules
**The Two Inks Rule.** Red marks who acts and the act of playing; navy marks who may challenge and the deck itself. A red element never means "challenge right" and a navy element never means "your turn".

**The Whiter Than Stock Rule.** Pure white (face) is reserved for card faces and hand stacks. Every other surface is stock, so a card is always the brightest thing on the table.

**The First Index Rule.** Pip also marks 1st place, and only on the corner index: the 1st podium card's two indexes, the 1st mini place card in Recent matches and the corner index of leaderboard rank 1. The face, the name and every other place stay ink or navy; 1st is never a red fill, a trophy or confetti.

## Typography

**Display Font:** Bricolage Grotesque (with Work Sans, ui-sans-serif), self-hosted variable woff2, used through the index utility at weight 800, width 80%, tabular lining numerals.
**Body Font:** Work Sans (with ui-sans-serif, system-ui), self-hosted variable woff2.

**Character:** The index face is a playing card's corner print: condensed, heavy, numeric. Work Sans is the plain voice of the game: neutral, readable, never shouting.

### Hierarchy
- **Display** (index, 52px, line-height 1): the reveal verdict only ("Bluff caught!").
- **Wordmark** (index, 64px, line-height 0.85): the "Bluff" wordmark at the top of Home, the product's name printed as a corner index. It is identity, not a heading style, and appears nowhere else.
- **Headline** (index, 30 to 34px): the pile count on the tuck label (34px, navy) and the pile review title (30px). On the Lobby top bar the room code is 30px with 0.06em tracking; the letters dealt into the Home code slots are 48px navy.
- **Numeral** (index, 19 to 26px): seat card counts (26px, 22px when dense), the taker line on the reveal (24px), rank options (22px), the latest claim (21px), the room code (20px), hand stack ranks (19px), countdowns. On the Lobby: the player count (22px, with the "/12" capacity in faint), timer chip values (19px) and the timer value non-hosts see (22px). Score-pad line numbers drop to 17px, right-aligned in a 24px column; code-slot corner letters are 15px. On Results: podium corner indexes are 30px for 1st and 24px for 2nd and 3rd (34px and 28px when fewer than three are placed) with a 14px ordinal suffix, and the player count is 22px. On the Leaderboard: wins 32px (line-height 0.85), the rank card numeral 19px with a 10px corner, matches played and the four stats 17px, the match player count 18px, mini place numbers 15px with a 9px suffix.
- **Title** (Work Sans 600, 16 to 18px): sheet titles (18px), your status line and claim-log heading (16px). The score pad heading "Lobby" is the one larger title (22px, 700, line-height 1). The Results heading is 26px bold; the Leaderboard heading and its panel titles (Standings, Recent matches) are 20px bold, line-height 1. Podium nicknames are 17px semibold (13 to 15px fluid when three are placed), standings nicknames 17px, set-aside and match nicknames 15 to 16px, all semibold.
- **Body** (Work Sans 500, 15 to 17px): seat nicknames (15px, 600), the latest-claim lead (17px), claim lines and hints (14 to 15px). Field labels and the "Turn timer" label are 15px at 600 above their control; input text is 17px; score-pad nicknames are 16px at 600; notes beside a name ("(you)", "offline") are 13 to 14px grey.
- **Button** (Work Sans 700): primary 19px with 0.02em tracking; secondary and danger 17px; quiet 15px at 600. The word "Off" among the timer chips is 16px bold Work Sans while the numeric chips use the index face.
- **Label** (Work Sans 700, 12px, 0.06em, uppercase): index tabs only ("Turn", "can challenge" sized up to 13px inside your panel, "Host" on the score pad).

### Named Rules
**The Corner Index Rule.** Every count, rank, code, timer and verdict is set in the index face; every other word is Work Sans. A sentence is never set in the index face except the verdict and the taker line on the reveal.

**The Tabular Count Rule.** Numerals that change in place (counts, countdowns) use tabular lining figures so tiles never reflow as a number ticks.

## Layout

Mobile portrait only, single column, capped at 576px (max-w-xl) and centred. The ground fills the viewport (min-height 100dvh).

Vertical order on the Game screen: a 56px top bar (Leave at left, room code, Claims at right); the seat grid; the pile centred in the remaining space; the player panel pinned to the bottom with safe-area padding (at least 12px).

The seat grid is three columns with 8px column gaps and 16px row gaps; above six opponents it becomes four columns with 12px row gaps and the seat note shortens. Above seven seats the pile scales to 76%.

The hand is an eight-column grid of 72px stacks with 5px column gaps. Actions stack under it: Pass and Challenge side by side (10px gap) over a full-width primary.

Spacing rhythm is 4/6/8/10/12/16/20px: 12px is the screen gutter and panel padding, 16px separates hand from lifted row, 20px pads sheets.

Home stands in one column with a 12px gutter and 24px top padding; its content block is centred vertically in the viewport. Order: the wordmark header (wordmark at left, two small tilted card backs, 38 by 52px at -12 and 6 degrees, at right, 24px above the form); an optional notice card; the form panel (16px padding, 20px top, 20px between fields, 8px from label to field) holding Nickname, the four code slots and Join; an "or" divider (hairline rules either side, 16px above and below); the full-width secondary Create room; and the Leaderboard link alone at the foot.

The Lobby reuses the Game's 56px top bar shape: Leave at left, the "Room code" label and the code at right. Below it, with 12px between them, sit the share strip and the score pad. The bottom panel is sticky to the foot with safe-area padding (at least 12px) and holds the Turn timer and Start for the host, or the timer value and waiting line for everyone else; its stock card is the player panel (16px radius, 12px padding, 12px between rows).

Results keeps the same frame: a 56px top bar with the 26px "Results" heading at left and the player count at right on one baseline; below it, 12px gutters and 16px between the podium and the set-aside panel; the bottom panel is the sticky player-panel card holding the full-width red Rematch for the host (or a 15px grey waiting line) over a secondary Leave. The podium row centres its cards on a shared bottom edge with 10px gaps.

The Leaderboard is one scroll: a 56px top bar with Back (grey, chevron) at left and the 20px "Leaderboard" heading centred, then the Standings panel and the Recent matches panel, 12px apart, with safe-area padding of at least 16px at the foot. Recent match players sit in a two-column grid that becomes three columns from 480px.

## Elevation & Depth

Depth is paper on a table: every raised surface carries a 1px translucent ink hairline plus a short soft drop shadow, and nothing glows. Sheets and the reveal sit on an ink scrim. Multi-card hand stacks show the edges of the cards beneath as stepped offset outlines, which is how a physical stack looks.

### Shadow Vocabulary
- **Card** (`0 0 0 1px var(--color-edge), 0 2px 4px #16161a1f`): resting stock and face surfaces: seat tiles, card backs, single hand stacks, rank options, review cards.
- **Lift** (`0 0 0 1px var(--color-edge), 0 8px 14px #16161a33`): a card picked up: lifted cards, revealed cards.
- **Press** (`0 0 0 1.5px var(--color-ink), 0 2px 6px #16161a2e`): the ink-edged secondary button.
- **Sheet** (`0 0 0 1px #ffffff33, 0 24px 48px #00000070`): sheets and the reveal card over the scrim.
- **Panel** (`0 0 0 1px var(--color-edge), 0 4px 14px #16161a24`): the player panel; on your turn the hairline becomes a 2px pip ring. The same shadow carries the Home form panel, the score pad and the Lobby bottom panel.
- **Active slot** (`0 0 0 2px var(--color-navy), 0 2px 4px #16161a1f`): the code slot that will take the next letter while the field has focus.
- **Selected chip** (`0 0 0 1.5px var(--color-ink), 0 2px 4px #16161a33`): the selected timer chip; unselected chips carry only the 1.5px ink outline.
- **Stack edges** (`2px -3px 0 -1px #fff, 2px -3px 0 0 #16161a40`, doubled at 4px -6px for three or more): the cards beneath a hand stack.

### Named Rules
**The Paper Edge Rule.** Every surface is outlined by a hairline of ink before it gets any shadow; shadows are short and soft. State is shown by changing the edge (ink, pip or navy ring), not by adding glow.

## Shapes

Gently rounded rectangles, sized like card stock: tabs 4px, hand stacks 6px, small cards 7px, seat tiles and quiet buttons 8px, medium cards 9px, buttons 10px, large cards 12px, panels and sheets 16px. Sheets and the reveal carry an inset navy frame (2px, 8 to 10px in), like the border printed on a card back. The pile's tuck-box label is a near-square box (4px) with a 2px navy border and a stock gap ring. The empty pile is a dashed navy outline at card size.

Inputs take the button radius (10px). Room code slots are portrait cards at 5:7 with the small-card radius (7px); an empty slot is a 2px dashed navy outline at 35%, the same device as the empty pile. Timer chips and the share strip take the tile radius (8px); the Home form, the score pad and the Lobby bottom panel are panels (16px).

On Results and the Leaderboard: podium cards are portrait 5:7 faces at the medium-card radius (9px); rank cards are 5:7 at the stack radius (6px); mini place cards, the unplaced slot and the leaver's small card back are 5:7 at the smallest card radius (card-xs, 5px). An unplaced player's slot is the dashed navy outline at 35% (1.5px at mini size, 2px on the empty leaderboard), the same device as the empty pile and empty code slot. The podium rule is a 2px navy bar with fully rounded ends.

## Components

### Buttons
Stock tiles with ink edges; only the primary is filled.
- **Primary (Play, Call, confirm call):** full-width pip fill, white 19px bold, 56px tall, 10px radius, red drop shadow. Pressed: pip-deep and a 1px drop. Disabled: faint fill, no shadow.
- **Secondary (Pass, confirm Leave):** stock with the press shadow (1.5px ink edge), 17px bold ink, 52px.
- **Danger (Challenge):** stock with a 2px pip ring and pip text, 52px. Confirmed through a sheet.
- **Quiet (Claims, Clear):** 44px, 1.5px ink outline, 15px semibold. Claims inverts to ink fill when the log is open.
- **Text actions:** Leave (grey with a chevron, top-left) and Cancel (grey, bottom of sheets); Close in the claim log is navy and underlined. Leaderboard on Home is the same navy underlined link (15px semibold, underline navy at 40%, offset 4px, navy-deep when pressed, 44px tall). Kick on a score-pad line is grey 15px semibold text, 44px tall, that turns ink and underlines when pressed.
- **Disabled secondary:** Create room, while a request is in flight, drops to a faint 1.5px outline and faint text.

### Seat Tiles
- **Default:** stock, card shadow, 8px radius, nickname (15px semibold) over the card count in the index face with a grey note.
- **Challenge right:** solid navy with stock text and "can challenge".
- **Turn:** a 2px pip outline plus a red index tab at the top-left edge; the tab carries a white countdown inset when timed.
- **Set aside:** dim ground, grey text, note reads offline, left, or a navy flag and place when finished.
- **Last cards:** count and note in pip.

### Index Tabs (signature)
Small uppercase label tabs (20px, 4px radius, 12px bold, 0.06em) clipped to the top edge of the tile they mark: red for the turn, navy for the challenge right. In your panel they grow to 30px. The countdown sits inside as a white face inset in the index face.

### The Pile (signature)
Up to four navy card backs fanned from a common pivot, with the tuck-box label on top: pile count (34px navy) over a navy rule over the round rank (pip, 0.12em tracking). The latest claim sits beneath: nickname in Work Sans, the claim in the index face.

### Cards
- **Card face:** pure white, rank and suit at top-left in the index face, a centre pip; large faces repeat the corner index rotated at bottom-right. Red suits and jokers in pip, black in ink. Jokers show a three-bell jester cap (red side lobes, ink centre, a white band with three pip diamonds) and JOKER stacked vertically in the corner index, on the hand stack too.
- **Card back:** a stock border around a navy-framed diamond lattice.
- **Hand stack:** a face-white tile with rank and up to four suit marks at top, a 22px count ribbon at the bottom (ink, navy when it matches the round rank), stepped card edges behind when it holds more than one card.
- **Lifted row:** lifted cards raised 4px with the lift shadow on a faint navy hatched tray.

### Sheets and Overlays
- **Sheet:** bottom-anchored stock card, 16px radius, sheet shadow, inset navy frame, 18px semibold title, Cancel at the foot; scrim is ink at 60%.
- **Reveal:** the same card over an 80% scrim; the verdict in the 52px index face (pip when a bluff is caught, ink when not), challenged cards flipping from navy backs to faces with a slight tilt, the taker line, and a navy countdown chip.
- **Claim log:** a stock drawer from the right under the top bar, 16px top-left radius, navy rule under the heading, hairline-divided rows; calls in bold, passes in grey.
- **Review banner:** a navy strip with stock text and the countdown.
- **Turn toast:** a red uppercase chip ("Your turn now") that drops in above your panel and fades after five seconds.

### Inputs / Fields
- **Style:** stock ground, 1.5px ink stroke at 30%, 10px radius, 48px tall, 14px horizontal padding, 17px medium ink text, grey placeholder, navy caret.
- **Label:** a 15px semibold Work Sans label 8px above the field, never a placeholder standing in for it.
- **Focus:** the stroke turns navy and the shared 2px navy focus outline (offset 2px) appears around it.
- **Error:** one centred line under the action that failed, announced as an alert.

### Room Code Slots (signature)
The room code is a ticket of four portrait card faces (pure white, 5:7, 7px radius) in a four-column grid with 10px gaps, laid over one transparent field that takes the typing. A filled slot carries its letter twice in navy, the way a card prints its rank: a 15px corner index at top-left and a 48px letter in the centre, on the card shadow. An empty slot is a dashed navy outline. While the field has focus, the slot that takes the next letter wears the active-slot ring and a 3px navy caret bar that pulses (only when motion is allowed). When the code arrives prefilled from a link, the four cards are dealt in with the drop motion, 70ms apart.

### Score Pad (signature)
The Lobby roster is a score pad on a stock panel. The heading "Lobby" sits left and the player count right ("5/12", capacity in faint) over a 2px ink rule. Under it are twelve numbered lines, 44px each, divided by edge hairlines, with a 1px navy margin rule at 40% running down the pad just right of the numbers. Filled lines carry the nickname, "(you)", a navy Host tab, an offline note and, for the host, Kick at the right edge. Empty seats stay printed as blank numbered lines with faint numbers. Offline members' lines turn set-aside grey with grey number and name. A newly seated name drops in.

**The Minimum Rule.** Line 3 is closed by a 2px navy rule instead of a hairline, with a small navy "3 to start" note (12px semibold) sitting on the rule; it marks the fewest players a game needs. The roster is never a progress bar or an avatar list.

### Share Strip
A slim stock strip (8px radius, card shadow) at the top of the Lobby: the invite link in 14px grey, underlined in edge and truncated, at left; a quiet Copy link button (at least 104px wide) at right. After a copy the button inverts to ink fill and reads "Copied" (or "Copy failed") for 2.5 seconds, announced politely.

### Timer Chips
A four-chip radio group (Off, 15 s, 30 s, 60 s) in four equal columns with 8px gaps, each 44px tall with the tile radius. Unselected chips are stock with a 1.5px ink outline; the selected chip fills with ink and its text turns stock, on the selected-chip shadow. Arrow keys, Home and End move and select; only the selected chip is in the tab order. Non-hosts see the chosen value as a 22px index numeral instead of the chips.

### Lobby Bars
- **Top bar:** 56px, Leave with its chevron at left; at right a 13px grey "Room code" label set on the baseline beside the 30px code in the index face.
- **Bottom panel:** sticky to the foot, the player-panel card. For the host: the "Turn timer" label over the chips, then the full-width red Start, disabled in faint until three to twelve players are seated, with a 14px grey hint "Needs 3–12 players." beneath while it is disabled. For everyone else: the "Turn timer" label and its value on one row over a 15px grey waiting line.

### Podium (signature)
The placed players are dealt face-up as portrait card faces (pure white, 5:7, 9px radius) in a centred row on a shared bottom edge with 10px gaps, in finishing order left to right. Each card prints its place as a corner index at top-left and again rotated 180 degrees at bottom-right, the number in the index face with a 14px ordinal suffix; the nickname sits centred on the face in semibold Work Sans (up to two lines), with a 13px grey "(you)" beneath on your own card.
- **Sizes by count:** one card is min(42%, 176px) wide; two are 42% and 36% of the row (capped 176px and 152px); three are 37%, 31.5% and 31.5% (capped 180px and 150px). Indexes and names step up when fewer than three are placed.
- **1st:** the widest card, lifted 6px on the lift shadow, its two corner indexes in pip. 2nd and 3rd rest on the card shadow with ink indexes.
- **Deal tilts:** -1.5, 1 and 2.5 degrees, so the row reads as cards laid by hand.
- **Deal:** each card drops in 140ms after the one before it, 1st first.

**The Podium Rule.** The placed players stand on a 2px navy rule; everyone else is set aside below it. Unplaced players and leavers never get a face card, and the podium is never a table row, a trophy or confetti.

### Set-Aside Lines
Below the podium rule, a stock panel (16px radius, panel shadow) of 44px lines divided by edge hairlines, dropping in after the podium, 60ms apart. Each line leads with a 22 by 30px mark in a 24px column: an unplaced player shows the empty dashed navy slot (1.5px, 35%); a leaver shows a small navy card back tilted -6 degrees and the whole line turns set-aside grey (dim). The nickname is 16px semibold grey with "(you)" beside it, and the result ("Unplaced", "Leaver") sits at the right in 13px grey.

### Rank Cards
Every standings row is led by a small portrait card face (32px wide, 5:7, 6px radius, card shadow) carrying its rank twice: a 10px corner index at top-left and a 19px numeral in the centre. Ranks 1 to 3 print in ink, with rank 1's corner index in pip; from 4th down the card prints in navy. Rank cards drop in 45ms apart (capped after 12 rows).

### Standings Rows
Hairline-divided rows with 10px vertical padding. Top line: the rank card, then the 17px semibold nickname over "matches played" (count in the 17px index face, ink, words 14px grey), and at the right the wins as a 32px index figure over a 13px grey "win"/"wins". Under it, the stat line: a four-column grid (8px column gap) of average finish, successful challenges, caught bluffing and bluffs got away, each value in the 17px index face over its 12px medium grey label. Rows keep the order the server gives.

### Recent Matches
Hairline-divided match rows dropping in 60ms apart (capped after 8). Each row: the end time (14px semibold) at left and the player count (18px index, ink, with 13px grey words) at right on one baseline, then the players in a two- or three-column grid. Each player is a mini 28px card beside the nickname:
- **Mini place card:** a pure white 5:7 face (5px radius, card shadow) with the place as a 15px corner index and 9px suffix, navy, pip for 1st. The nickname beside it is ink.
- **Unplaced slot:** the dashed navy outline (1.5px, 35%) at the same size.
- **Leaver card:** a small card back: stock with 3px padding around a navy-framed lattice.
Unplaced and leaver nicknames turn grey with their 12px grey label ("Unplaced", "Leaver") beneath.

### Leaderboard Panels
Standings and Recent matches each sit on a stock panel (16px radius, panel shadow, 12px padding, 4px at the foot). The 20px bold title sits over a 2px ink rule, the same rule as the score pad heading.

### Loading, Error and Empty States
All three are stock panels with the panel shadow, drawn from the deck rather than a spinner or an illustration.
- **Loading:** two small card backs (38 by 52px, tilted -12 and 6 degrees, as on Home) that pulse only when motion is allowed, over "Loading…" in 15px grey; announced as a status.
- **Error:** a single small card back tilted -6 degrees beside "Couldn’t load the leaderboard" (16px semibold) over the message (15px grey); announced as an alert.
- **Empty:** three empty dashed navy slots (40 by 56px, 7px radius, 2px at 35%) over "No matches played yet" (17px semibold) and a 15px grey line.

### Motion
- **Flip** (520ms, cubic-bezier(0.16, 1, 0.3, 1)): the reveal's card turn, staggered 140ms per card after 250ms.
- **Drop** (420ms, same curve): the turn toast arriving.
- **Deal** (the drop motion, 70ms apart per slot): prefilled room code slots arriving on Home. A newly seated score-pad name arrives with the same drop. On Results the podium is dealt 140ms per card and the set-aside lines follow 60ms apart; on the Leaderboard rank cards drop 45ms apart and match rows 60ms apart.
- Presses translate by 1px; lifts by 2 to 4px. Both keyframe animations are removed under reduced motion, and the code-slot caret only pulses when motion is allowed.

## Do's and Don'ts

### Do:
- **Do** set every count, rank, room code and timer in the index face (Bricolage Grotesque 800, 80% width, tabular lining numerals).
- **Do** mark whose turn it is with pip and the challenge right with navy, every time, on every surface.
- **Do** keep pure white (face) for cards and hand stacks; build every other surface from stock.
- **Do** outline every raised surface with the ink hairline (edge) before adding a short soft shadow.
- **Do** frame sheets and the reveal with the inset 2px navy border.
- **Do** keep every tap target at least 44px tall; primary actions are 52 to 56px and full width.
- **Do** focus with a 2px navy outline offset 2px.
- **Do** build text inputs from stock with a 1.5px ink stroke at 30% that turns navy on focus, labelled above in 15px semibold Work Sans.
- **Do** keep the roster as numbered score-pad lines: empty seats stay as blank numbered lines and the minimum is the navy rule under line 3.
- **Do** deal placed players as face-up podium cards on the navy podium rule, 1st lifted and widest, and set unplaced players and leavers aside below it.
- **Do** lead every leaderboard name with a rank card: ink for 1 to 3, navy from 4th, pip only on rank 1's corner index.
- **Do** mark an unplaced player with the empty dashed navy slot and a leaver with a small card back.

### Don't:
- **Don't** use felt green, casino gold or any third chromatic hue; the table is card stock, not a felt-green app.
- **Don't** use the index face for running sentences; words are Work Sans.
- **Don't** use red for anything that is not the turn, the act of playing, a red suit, a caught bluff, last cards, urgency, or the 1st place corner index (a finishing place or leaderboard rank 1).
- **Don't** add glows, smooth colour gradients, or long diffuse shadows; depth comes from paper edges, and the only patterns are the printed navy line lattices (ground, card back, lifted tray).
- **Don't** use uppercase label text outside index tabs and the turn toast.
