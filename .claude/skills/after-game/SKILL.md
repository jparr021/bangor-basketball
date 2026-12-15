---
name: after-game
description: Everything that follows a Bangor game, from its Hudl box-score report (PDF) - fill the game's player rows in the season Google Sheet, add the opponent's box score and half scores, draft the game write-up for approval, rebuild and commit. Use whenever the user shares, drops or mentions a game's Hudl PDF or says a new game report is in the Hudl folder.
---

# After the game: one Hudl PDF, every update

The user drops each game's **Hudl box-score report** in the season's Hudl folder in Google Drive
(2026-27: folder `1BdfNjGdr7_RvSPXazzyto6Qg_0ZzYI9_`) and tells you which game. Hudl is the source of
the season's stats (decided 2026-12-09). Bound is no longer pasted, but its old Athlete formats still parse.

Do the steps **in this order**: the write-up checks its numbers against the sheet, so the sheet has
to be filled from the same PDF first. Show the user a short checklist of what was done at the end.

Never automate Hudl or Bound websites (their terms ban bots). Only read PDFs the user put in Drive.

## 1. Read the report
- Find it with the Drive connector (`search_files`, `parentId = '<folder>'`) and read it with
  `read_file_content`. The **date inside the PDF** is right; file names are sometimes a day off.
- Header line: `BHS @ Cashton - Dec 8, 2026 - W 65-58`. "Period Stats" gives the half scores
  (`Team 1 2 Final BHS 37 28 65 28 30 58` = Bangor 37|28, opponent 28|30).
- Player table columns: `Name Pts FG 3FG FT +/- MINS OREB DREB AST DEFL STL BLK TO FOUL CHG`.
  PDF text wraps mid-row; the values stay in order, so join each player's tokens before splitting.
  +/- is a sign then a number (`+ 10`, `- 3`), or a bare `0`.
- Team stats are two values per stat (Bangor, then opponent) in the order the labels are listed:
  FG%, eFG%, 2FG, 2FG%, 3FG, 3FG%, FT, FT%, PPP, transition pts, pts off TO, 2nd-chance pts,
  paint pts, OREB, DREB, AST, DEFL, STL, BLK, TO, PF, (charges).

**Check before writing anything:** for each player 2·FGM + 3PM + FTM = Pts, and the players add up to
the final score for both teams. Stop and tell the user on any mismatch, an "Unknown Athlete" on
Bangor's side, or a name that isn't on the roster; don't guess.

## 2. Season sheet (Bangor's box score)
Sheet for 2026-27: `1iflz79lEmSqx9793UerVfy_hy_xVL3QgV9ArvPNJFJo`, tab `2026-27 Game Stats`.
Header: `Opponent | Date | Athlete | MIN | Plus/minus | FGMA | FGPCT | 3PMA | 3PPCT | eFGPCT | FTMA |
FTPCT | ORB | DRB | RBD | AST | STL | BLK | CHG | DEFL | A/TO | TO | FL | PTS | VPS`.
- Read the tab first. Append the game's rows after the last row; one row per Bangor player.
- Opponent as the Schedule tab names it; Date as `12/8/2026`. **Write Opponent and Date in a
  separate call from the stats**, and read a row back: the converter needs Date as a real date and
  shot cells like `2/7` as text, not dates. If the game's rows already exist (a Bound paste), rewrite
  only columns C:Y in place and leave A:B alone.
- Athlete as `1, Holton Reetz, SR` (class from the player's earlier rows, else `overrides/rosters.csv`).
- Percentages as `42.86%` text, `0.00%` when no attempts; eFG = (FGM + 0.5·3PM)/FGA.
  RBD = ORB + DRB. A/TO = AST/TO rounded to 2, `INF` when TO is 0 and AST > 0, `0` when both are 0.
  VPS: Hudl doesn't have it; leave blank (or keep Bound's value if the row had one).
- If the sheet already had numbers for the game, list every difference for the user. Hudl wins
  when its player numbers add up to its own team totals.

## 3. Opponent box score and half scores
- `overrides/opponent_boxscores.csv`: one row per opponent player,
  `date,team,number,name,class,fgm,fga,tpm,tpa,ftm,fta,oreb,dreb,reb,ast,stl,blk,chg,to,pf,pts`.
  Class blank. Title-case names Hudl writes in capitals; "Unknown Athlete" becomes `Unknown`.
- `overrides/line_scores.csv`: `date,1|2,<bangor halves>,<opp halves>,<bangor>,<opp>,,Hudl,,`
  (follow the existing 2026-27 lines). Leave `recap` empty: the game write-up replaces it.
- If the user gives a Hudl recap or replay link, add it to `overrides/hudl_video.csv` by hand.

## 4. Game write-up
Follow `overrides/game_stories/STYLE.md` exactly (the model story is
`2026-11-30-black-river-falls.txt`). Save as `overrides/game_stories/<date>-<opponent-slug>.txt`.
- Pull context from the rebuilt site data (step 5's convert/records run first is fine): season and
  conference record, streak, head-to-head with the opponent, record-book marks, career milestones.
  Next game from the season's schedule.
- No byline. No quote goes live unless Coach Nick Meacham approved it: with no real quote, draft one
  on a `QUOTE TO CONFIRM:` line (the build hides it).
- Give three headline options in the reply; the user picks one for `title:`.
- **Show the draft and wait.** It is not published until the user says so.

## 5. Rebuild, check, commit
- `./build.sh` (fetches the sheet, converts, validates, builds, checks links). Then confirm in
  `data/player_games.csv` that the game's rows are there with the right names and classes, that
  `data/conversion_warnings.txt` has nothing new for the season, and the game page in `site/` shows
  both box scores and the half scores.
- The build also reprints the media guide PDF (`overrides/media_guide/`) when the game changed it; commit it
  with the rest.
- Commit the data and overrides (the story only once approved) with a message naming the game, and
  push only when the user says to (pushing redeploys the live site).
