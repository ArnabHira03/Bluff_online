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

<!-- impeccable:design-map -->
Name: Bluff
Colors: primary: pip #c8202f; secondary: navy #23356b; neutral: stock #fbf8f2; primary: pip-deep #8e1520; secondary: navy-deep #182550; neutral: face #ffffff; neutral: ink #16161a (+4 more in the sidecar)
Fonts: Bricolage Grotesque (display, headline, numeral); Work Sans (title, body, button, label)
Spacing: hair 4px, xs 6px, sm 8px, md 10px, gutter 12px, lg 16px, sheet 20px
Radius: tab 4px, card-xs 5px, stack 6px, card-sm 7px, tile 8px, card-md 9px, button 10px, card-lg 12px, panel 16px
North Star: "Card Stock"
Rules:
- The Two Inks Rule. Red marks who acts and the act of playing; navy marks who may challenge and the deck itself.
- The Whiter Than Stock Rule. Pure white (face) is reserved for card faces and hand stacks.
- The Corner Index Rule. Every count, rank, code, timer and verdict is set in the index face; every other word is Work Sans.
- The Tabular Count Rule. Numerals that change in place (counts, countdowns) use tabular lining figures so tiles never reflow as a number ticks.
- The Paper Edge Rule. Every surface is outlined by a hairline of ink before it gets any shadow; shadows are short and soft.
- The First Index Rule. Pip also marks 1st place, and only on the corner index: the 1st podium card, the 1st mini place card and leaderboard rank 1.
- (+2 more)
Elevation:
- Card: 0 0 0 1px var(--color-edge), 0 2px 4px #16161a1f
- Lift: 0 0 0 1px var(--color-edge), 0 8px 14px #16161a33
- Press: 0 0 0 1.5px var(--color-ink), 0 2px 6px #16161a2e
- Sheet: 0 0 0 1px #ffffff33, 0 24px 48px #00000070
- Panel: 0 0 0 1px var(--color-edge), 0 4px 14px #16161a24
- Active slot: 0 0 0 2px var(--color-navy), 0 2px 4px #16161a1f
- Selected chip: 0 0 0 1.5px var(--color-ink), 0 2px 4px #16161a33
- Stack edges: 2px -3px 0 -1px #fff, 2px -3px 0 0 #16161a40
Don't:
- Don't use felt green, casino gold or any third chromatic hue; the table is card stock, not a felt-green app.
- Don't use the index face for running sentences; words are Work Sans.
- Don't use red for anything that is not the turn, the act of playing, a red suit, a caught bluff, last cards, urgency, or the 1st place corner index (a finishing place or leaderboard rank 1).
- Don't add glows, smooth colour gradients, or long diffuse shadows; depth comes from paper edges, and the only patterns are the printed navy line lattices (ground, card back, lifted tray).
- Don't use uppercase label text outside index tabs and the turn toast.
Full: .impeccable/design-full.md (read a section when you need its detail)
