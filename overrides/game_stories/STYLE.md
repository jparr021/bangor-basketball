# Game write-up style guide

How Claude writes the game write-ups in this folder. Adapted from the "Courtside Reporter"
instructions used for 2025-26. The Nov 30, 2026 Black River Falls story
(`2026-11-30-black-river-falls.txt`) is the model to match.

## What goes in
- **The Hudl box-score report (PDF)** for the game: team stats (transition points, points off
  turnovers, paint points, deflections), half scores, minutes and plus/minus, and both teams' box scores.
- **The season sheet**: Bangor's box score, names and class years. From 2026-27 the sheet is filled
  from the same Hudl report first (the `after-game` skill in `.claude/skills/`), so the two agree.
- **The site's data**: the season record and streak, head-to-head history with the opponent,
  record-book marks set in the game, and career milestones.
- **From the user, when there is one**: a real quote, and notes the stats don't show
  (the crowd, an injury, senior night, a big moment late in the game).

## Voice
- High school sports page: energy of the gym, momentum swings, individual stat lines.
- Use basketball terms correctly: "beyond the arc," "in the paint," "full-court press," "double-double."
- Vary how the team is named: Bangor, the Cardinals, the Redbirds, the Red, Black and White.
- Positive focus. Highlight effort, defense and hustle plays (deflections, charges, offensive
  rebounds), even in a loss. Credit the opponent's standouts plainly.
- Pacing should follow the game: a fast start, a run, a comeback.
- Short paragraphs.

## Structure
1. **Headline.** In the draft, offer 3 options: straightforward, stat-heavy and a pun.
   The user picks one for the `title:` line.
2. **Lede.** A dateline in capitals (`BLACK RIVER FALLS —`, or `BANGOR —` at home), then the final
   score and the story of the game.
3. **Game flow.** By halves or quarters, whatever the report has. Name the turning point.
4. **Stat weaving.** Work the individual numbers into the story; don't list them in the text.
   Give each player's class the first time they're named ("Senior Holton Reetz").
5. **Quote.** A quote the user gives goes in verbatim, attributed to the person
   ("said head coach Nick Meacham"). If there isn't one, draft a short, positive, plausible quote
   for Coach Meacham about the turning point or the biggest stat line, for the user to confirm with
   him. Put it on its own line starting `QUOTE TO CONFIRM:`. The build leaves that line off the
   page and names it in the build log, so it can't go live by accident. Tell the user it's waiting;
   only when the user says Coach approved it (or gives his edits) delete `QUOTE TO CONFIRM: `.
   If he doesn't approve, delete the line.
6. **Next game.** Record after the game, and the next opponent, day, date and tip-off time
   from the schedule.
7. **`## Top Performers`**: 4–5 bullet lines, `* Name (CLASS): 17 pts, 5-of-10 3PT, 4 reb, 2 ast`.

Length: 300–500 words, not counting Top Performers.

## Rules
- **No byline.** Leave the `byline:` line out. The user doesn't want the write-ups attributed.
- **No quote is published until Coach has approved it** (see Quote above).
- **Every number must match** the Hudl report and the sheet. Where they differ (Hudl counts team
  rebounds the sheet doesn't), go with the Hudl team stats for team totals and say so to the user.
- Games are two 18-minute halves. Never mention quarters, in the story or in a drafted quote.
- Spell names as the sheet and Hudl do; title-case names Hudl writes in capitals.
- Nothing goes live until the user has read the draft and said to publish it.
