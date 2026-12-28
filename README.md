# Bangor Cardinals Boys Basketball — history site

A static website with Bangor High School (WI) boys basketball history: every season, box scores, player pages, the record book, coaches, opponents, game film and live streams. It's hosted on Vercel.

## Folders
| Folder | What's in it |
|---|---|
| `source-sheets/` | One Excel file per season, downloaded from Google Sheets. **This is the raw data.** |
| `overrides/` | Things maintained by hand (see below). |
| `data/` | Generated. The cleaned-up standard dataset (see `data/README.md`). |
| `scripts/` | The converter, checks, record calculations, site builder and film matcher. The site builder is `build_site.py`, which runs the modules in `scripts/sitegen/` (its docstring lists what each one does). |
| `tests/` | Automated tests (see *Tests*). |
| `site-src/` | Page templates, styles and the logo. The browser-tab and home-screen icons and the smaller copy of the logo in `site-src/static/img/` are made from the logo by `scripts/make_icons.py`; run it again if the logo changes. |
| `site/` | Generated. The finished website (Vercel builds this itself). |

### `overrides/`
| File | What it's for |
|---|---|
| `current_season.json` | The current season and its Google Sheet link. |
| `season_history.csv` | Year-by-year record, coach and notes from the record book, 1914 to today. |
| `historical_records.csv` | Record-book marks older than (or missing from) the stat sheets. A `source` of `newspaper` labels a mark from a newspaper box score instead of the record book. |
| `season_results.csv` | Results for seasons before the stat sheets, typed in from a printed list (a yearbook page, a schedule recap, old newspaper columns): game number in order (blank when a source doesn't say which game of the season it was), opponent, score (a `result` of W or L when part of the score is lost), and the date and site (`home`/`away`/`neutral`) when the source gives them. When every game in a season has a date and site (2001–02), the season becomes a regular season: each game gets a game page, newspaper clippings in `line_scores.csv` and `newspaper_stats.csv` attach to it by date, and its games count in head-to-head and game records. Otherwise the season gets a results page in the same layout, with no game pages, and its games stay out of head-to-head records. |
| `stories/` | Archive writing about a season, such as old newspaper columns or interviews, one `.txt` file each. A few `key: value` lines (`season`, `slug`, `title`, `kicker`, `summary`, `byline`, `credit`, and `results_note`, which shows under the results) come first, then a `---` line, then the text: `# ` starts a part, `## ` a section, `> ` a note set apart, and other lines are paragraphs. Each becomes a page linked from the top of its season page. |
| `game_stories/` | Your own write-up of a game, one `.txt` file each (name it like `2026-11-30-black-river-falls.txt`). It shows on the game page in place of the automatic game summary. Same format as `stories/`: `date` (YYYY-MM-DD), `opponent` (needed only when there were two games that day), `title` and an optional `byline` (leave it out for no author), then a `---` line, then the text: one paragraph per line, `## ` for a heading like *Top Performers*, and `* ` for a bulleted list item. A line starting `QUOTE TO CONFIRM:` (a proposed quote the coach hasn't approved yet) is left off the page and named in the build log; delete those words once he approves it. `STYLE.md` in the folder is how Claude writes them. |
| `rosters.csv` | Rosters from game programs for seasons with no player stats (season, number, name, position, height, grade, source). They show on the season's results page, with the class year worked out from the grade. Rows for the current season are its roster before the first game: they show on the season page and the home page (until then, the season page lists last season's returning players). |
| `same_names.csv` | Two different players with the same name (season, name, page, note). The roster lines for that season and name get their own player page at the `page` address (for example `john-bosshard-1939`) instead of sharing one. |
| `identify.csv` | Names the sources leave unclear (season, name, question), such as two players listed as D. Hussa. They show in the *Who's who* list on the *Help fill in the gaps* page, so alumni can say who's who. Remove a row once it's answered. |
| `honors.csv` | Honors and awards (season, name, honor, note): All-Conference picks (1st team, 2nd team, honorable mention), All-State and area honors, the team's season awards (MVP, offensive and defensive MVP, best rebounder, best free-throw shooter, most improved, spirit) and captains, typed in from the coach's season summaries. They make the *Honors and awards* page (`/history/honors`), an Honors card on each season page and player page, and a search entry. A full name links to the player listed under that name that season, or to the one roster line with his initial ("L. Friell" for Lee Friell). The honor names the site knows are listed in `HONOR_GROUPS` in `scripts/sitegen/players_index.py`; use one of those. |
| `season_totals.csv` | Player season totals typed in from a printed season stat sheet (1941–42, 1984–85 to 1997–98, 2001–02 and 2002–03), with the same column names as the sheets' season tabs. FGM/FGA include 3-pointers. A row named `Team` holds the sheet's printed team totals, used for the team row and team season records. A career from before 2007–08 counts as complete when every season he could have played has a stat sheet: no season without one between his first and last, and the season before and after either has a sheet, is ruled out by his class year (freshman or senior), or has a roster that doesn't list him. Complete careers are ranked in the career records and leaderboards; the rest are marked partial: their stats show on their pages and in season records, but not in career records or leaderboards. A complete career missing a stat for one of its seasons (1994–95 has no assists or steals) isn't ranked in that stat. |
| `line_scores.csv` | Scores by quarter for games the sheets don't have them for (from Bound, newspaper clippings and so on), keyed by date. The `recap` column is a sentence or two about the game, shown on the game page in place of the automatic game summary (see *Game summaries*). `site` fills in home/away when the schedule has none, and `neutral` overrides it (a playoff game at another school); `event` names the round and place. |
| `opponent_boxscores.csv` | Opponent box scores from other sources, keyed by date. |
| `newspaper_stats.csv` | Leading scorers and rebounders from newspaper clippings (date, team, number, name and any box-score columns: fgm, fga, tpm, tpa, ftm, fta, reb, ast, blk, pts), for games with no box score. They show on the game page and in player game logs, marked as partial. They don't add to season totals that come from a season stat sheet, and don't count as a player's game highs. |
| `boxscores.csv` | Full Bangor box scores typed in from a printed stat sheet (date, team, number, name and the box-score columns), for a game the season sheet has no stats for, or only points. A printout replaces the sheet's game tab. They count like any box score on the game page, in game records and in game highs. In a season whose sheet tracks only points (2012–13), they add only points to the season totals, and a player's points and games that season come from the box scores rather than the sheet's season tab, which counted some of these games for some players. |
| `team_game_stats.csv` | Team totals for games with no box score by player (date, team, then fgm, fga, tpm, tpa, ftm, fta, oreb, dreb, reb, ast, stl, to, pf, chg, pts and source), one row for Bangor and one for the opponent, from a yearbook's game-by-game team stats (1997–98). They show as a Team stats table on the game page, and Bangor's count in the team game records. FGM/FGA include 3-pointers. |
| `photos.csv` + `photos/` | Team photos and player headshots (see *Photos*). |
| `grad_years.csv` | Class years (name, grad_year, note) for players the sheets don't give one for, or to fix an estimated year. Also on the admin page's *Class years* tab. |
| `career_totals.csv` | Official career totals where the stat sheets are incomplete. |
| `composite_careers.csv` | Varsity career totals for 1963–64 to 1972–73, from a typed composite stat sheet (transcribed in full, with its typing errors flagged, in `transcriptions/1964-73-composite-stats.xlsx`). Numbers are as typed. `page` is only for a player whose page address isn't his plain name. `coverage` is `full`, or `from 1963-64` / `through 1972-73` for a career that began earlier or went on later: those show on the player's page but aren't ranked. `hold` names stats (separated by `\|`) that contradict the rest of the line and aren't shown; `note` says why. Joe and Jerry Steigerwald, Dean and Doug Hussa and Curt Bosshard are on the sheet but left out until it's known which roster lines are theirs. |
| `game_film.csv` | YouTube film for each game (filled by the film matcher, editable by hand). |
| `site.json` | The corrections form link for the footer (see *Corrections form*). |
| `media_guide.json` + `media_guide/` | The media guide's hand-written parts (quick facts, contacts, coaching staff, the coach's bio, player bios), and the guide's printed PDF (see *Media guide*). |
| `news_stories.csv` | Local news stories linked to games and players (filled by the story finder, editable by hand). |
| `admin_log.jsonl` | The admin page's change list, one line per change, used for its *Recent changes* and Undo (see *Admin page*). Don't edit it by hand. |

## During the season (automatic)
1. The current season's Google Sheet is shared as **Anyone with the link → Viewer**, and its link is in `overrides/current_season.json`.
2. After each game, add the game's stats tab as usual. Put the final score in the **Schedule** tab's *Result* column (for example `W 77-53`).
3. The Schedule tab can also have:
   - a **Time** column (or just leave the time, like `7:00 PM`, in the Result column until the game is played)
   - a **Stream** column with the livestream link. Paste the link, or link the text "Watch".
   - a **Film** column with the YouTube link.
4. Every 3 hours (November–March), GitHub tells Vercel to rebuild. Vercel downloads the sheet and republishes. On game nights it also rebuilds every 20 minutes from about 7 to 11:40 pm, so the final score appears soon after it's entered. To refresh right away: GitHub → Actions → *Refresh site* → **Run workflow**.

New games flow into season stats, player pages, career totals and the record book automatically.

**On game day** every page shows a "Game today" banner under the menu, with the livestream link. Pages correct their own labels to the visitor's time (Wisconsin time): *Today*, then *Live now* from just before the start time until about 2¼ hours later, then *Score coming soon* until the score is in the sheet and the next rebuild runs. Without a start time, the game counts as over at 10:30 pm. After the game, a livestream link to that one game becomes *Watch replay*; a link to a channel page is hidden.

**Before each game** its page shows a *Head to head* preview: Bangor's all-time record against that opponent (and at that site, and in the playoffs for a playoff game), the current streak, the last meeting and who led Bangor in it, the average score, the biggest win and worst loss, and how today's players have done against them. The home page's upcoming games show the series record. It all comes from games already in the data, so there's nothing to fill in.

**Calendar feed.** Each build writes the current season's schedule to `/schedule.ics`. The *Add to calendar* button on the season page and the home page's upcoming games subscribes to it in Google Calendar, Apple Calendar (iPhone, iPad, Mac) or Outlook. Each game is one event with the start time, location and livestream link. Time changes, postponements and final scores (`W 77–53 · Bangor vs Arcadia`) update on people's calendars the next time their calendar app checks: every few hours for Apple and Outlook, and up to a day for Google. Games without a start time are all-day events.

**Sheet check.** Each build looks for likely mistakes in the sheets: a missing final score for a game already played, a W with the lower score, a date in the wrong year, the same game listed twice, an opponent or player name spelled two ways, made shots that don't add up to a player's points, and more. The current season's findings are printed in the Vercel build log and listed at **/sheet-check**, a page that isn't linked from the site or shown to search engines. Nothing on the list stops the site from updating. To see the same list on your computer: `.venv/bin/python scripts/sheet_check.py` (add `--all` for every season).

## End of season
1. Download the final sheet (File → Download → Microsoft Excel) into `source-sheets/` as `YYYY-YY Stats.xlsx`. The build already keeps a copy there.
2. Add the season's line (record, coach, notes) to `overrides/season_history.csv`, or on the admin page's *Seasons* tab.
3. In `overrides/current_season.json`, change `season` and `sheet_url` to next year's sheet.

## Game summaries
Every finished game's page opens with a short paragraph about the game, written during the build by `scripts/recaps.py`. It uses only what's in the data: the score and where it was played, the leading scorers (and rebounds, assists and so on when there's a full box score), how the game went by quarter (a comeback, a lead that slipped away, overtime, a big quarter), a top-3 record-book mark, the opponent's top scorer, and the season record and streak afterward. It's at most five sentences and adds no adjectives the numbers can't back up. A `recap` in `overrides/line_scores.csv` replaces it for that game, so a newspaper's account always wins, and a full write-up in `overrides/game_stories/` replaces both. There's nothing to fill in. New games get a summary as soon as the score and box score are in the sheet.

## On this day
The home page has an "On this day" card: up to three games or record-book nights from today's date in past seasons, one per year, playoff games and record nights first. Each is a one- or two-sentence summary (the same writer as the game summaries) linking to the game, or to the record book for a game with no page. The build writes them all to `static/on-this-day.js`, and the visitor's browser picks today's date in Wisconsin time, so the card stays right between rebuilds and through the summer. With nothing on today's date it shows *This week in Bangor history* (three days either way), and in the off-season *From the archives*: a few of the biggest nights, the same ones all day. New games and record-book marks with a date join automatically.

## Players from before the stat sheets
Every player named in `rosters.csv`, `historical_records.csv` or a newspaper clipping of a results-only game (`newspaper_stats.csv`) gets a player page, even with no stats. It shows his seasons (number, position, height and grade from the roster, the team's record that year), his record-book career totals and top-10 marks, and the clippings that name him. He's in the Players list (marked *Archive*), his graduating class, search, and everywhere else his name appears. There's nothing to fill in: add a roster, a record-book line or a clipping and the page appears or grows on the next build.

A last name alone (`Schroeder` on a team-photo list) gets no page, since it can't be told apart from another player with the same name. Write the full name in `rosters.csv` when it's known. A player spelled two ways gets two pages: fix the spelling in the override file so both match. Two different players with the same name (John Bosshard of 1917–18 and of 1937–39) share one page until they're split: add a line to `overrides/same_names.csv` for each season of the later player, with a new page address like `john-bosshard-1939`. This works for roster lines; a headshot in `photos.csv` and record-book marks still go to the page of the plain name.

## Admin page
`/admin` on the live site (it isn't linked anywhere or shown to search engines) is for keeping the site up to date from a browser or phone, without editing files. Sign in with the admin password. Each change is saved to GitHub as one commit and is on the site after the next rebuild, usually 2–3 minutes. The tabs:

- **Photos.** Add a team photo to a season or a headshot to a player (see *Photos*), or remove one.
- **Game links.** Choose a season and a game to see what's linked on its page (news stories, news videos, photo galleries, YouTube film, Hudl replays and recaps), then edit, remove or add one. Paste a link and the page guesses what it is and who published it. These are lines in `news_stories.csv` (GX3 galleries are its `photos` lines), `game_film.csv` and `hudl_video.csv`. A removed story or film stays in its file marked `matched_by` = `removed`, so the story finder and film matcher don't add it back, and the build skips it. Scores, stats and the livestream link still come from the season's Google Sheet.
- **Rosters.** Choose a season to see its roster from `rosters.csv`, then edit, remove or add players.
- **Seasons.** A season's line in `season_history.csv`: wins, losses, ties, coach and highlights. For the current season the record is counted from the sheet's games, so only the coach and highlights matter until it ends.
- **Class years.** Choose a player to see their class year on the site and where it comes from, and save a correction (`grad_years.csv`). The tab also lists every player whose year is only estimated (from the last season played), with a **Fix** button.
- **To review.** What the story finder and film matcher weren't sure about (`data/stories_review.csv`, `data/film_review.csv`), with the reason and the games they might be. Open a story or video to check it, then link it to a suggested game, any other game that season, or (for a story) a player's page, or choose **Not this**. Either way it leaves the list in the same commit. A dismissed one is kept in `news_stories.csv` or `game_film.csv` marked `removed`, so the finders never suggest it again. A video the film matcher already linked (its title's date was a day off) shows where it's linked now, with **Looks right**. The tab shows how many are waiting.
- **Recent changes.** Every change made on the page, newest first, with an **Undo** button. Undo puts the line (or photo) back the way it was, as a new commit. If the same line was changed again afterward, undo the later change first. The list lives in `overrides/admin_log.jsonl`. Changes made directly in GitHub or on a computer don't appear in it, but every change is a commit, so anything can also be undone from GitHub.

**Editing right on the site's pages.** When you sign in on `/admin` with *Show edit buttons on the site's pages on this device* ticked (it is by default), that phone or computer gets edit buttons on the site itself for 30 days, or until you sign out. A small black **Admin** bar sits in the bottom corner of every page, with **Edit this page**, a link back to the admin page, and **Sign out**. *Edit this page* opens a panel for what's on that page:

- **A season page:** add a team photo; the record, coach and highlights; and, for seasons without stat sheets, the roster (add, edit or remove players). The "No team photo yet" box gets an **Add team photo** button.
- **A player page:** add a headshot (the placeholder gets an **Add photo** button) and save a class year.
- **A game page:** the news stories, news videos, photo galleries, YouTube film and Hudl links on it: add one or remove one.

Each change is saved exactly as on the admin page: one commit, listed under *Recent changes* with Undo, and on the site after the next rebuild. Scores and stats still come from the Google Sheet. Visitors never see or download any of this: `site.js` loads the editing code (`static/admin-edit.js`) only on a device with the sign-in key. The key is a signed, expiring token from the server (not the password), and changing `ADMIN_PASSWORD` cancels every device's key. A headshot or class year for one of two players with the same name (a split page like `john-bosshard-1939`) still has to be added by hand, since both are saved by name.

*One-time setup* (the page says "isn't set up yet" until this is done):
1. **GitHub token.** On GitHub: your picture → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**. Name it `bangor-admin`, set an expiration (a year is fine; you'll get an email before it runs out), under **Repository access** choose **Only select repositories** → `bangor-basketball`, and under **Permissions** → **Repository permissions** set **Contents** to **Read and write**. Generate it and copy the token.
2. **Vercel settings.** In Vercel: the project → **Settings** → **Environment Variables**. Add `GITHUB_TOKEN` (paste the token) and `ADMIN_PASSWORD` (a long password you don't use anywhere else). Tick **Production**, then save.
3. **Redeploy** (Vercel → **Deployments** → the latest one → ⋯ → **Redeploy**) so the settings take effect. Then open `/admin` and sign in.

To change the password, edit `ADMIN_PASSWORD` in Vercel and redeploy. If the token expires, make a new one the same way and replace `GITHUB_TOKEN`. The admin page's server side is `api/admin.js`, a Vercel function; it only runs on Vercel, so `/admin` on a local build shows the page but can't save.

## Photos
Season pages have a spot for the team photo and player pages for a headshot. Until one is added, the page shows a placeholder (a dashed "No team photo yet" box, or the player's jersey number or initials) with a link asking visitors to share one.

**The easy way: the admin page** (see *Admin page*). On the *Photos* tab, choose *Team photo* and the season or *Player headshot* and the player, pick the photo, add a caption and credit if you like, and tap **Publish**. It works from a phone. The photo is shrunk in the browser and saved to GitHub (the file in `overrides/photos/` and its line in `overrides/photos.csv`, in one commit). The same tab lists every photo with a **Remove** button.

**By hand:**
1. Put the image file (JPEG, PNG or WebP, any size) in `overrides/photos/`.
2. Add a line to `overrides/photos.csv`: `kind` (`team`, `player`, or `guide` for a media guide cover that isn't the season's team photo), `season` (for a team or guide photo, e.g. `1925-26`), `player` (for a headshot, the name as the site spells it), `image` (the file name, or a full `https://` link to a photo hosted elsewhere), and an optional `caption` and `credit`.
3. Rebuild. The build shrinks each photo to a web size (team photos 1,600 px wide, headshots 600 px) so pages stay fast. A season can have more than one team photo. A file listed but missing is skipped and named in the build log.

Only add photos you have permission to share (your own, the school's, or with the photographer's OK).

## Help fill in the gaps
`/history/gaps` (linked from the History page and in search) shows what the site has for every season: results, box scores, player stats, a roster and film. Seasons with everything are marked complete. A "Most wanted" list shows title and tournament teams whose results are still missing, and the page explains what kinds of old material help. It's all worked out from the data each build, so adding a season's results, rosters or clippings updates it automatically. Its "Share something" buttons appear once the corrections form is set up (see *Corrections form*).

## Media guide
`/media-guide` is the season's media guide: a 26-page book (cover, contents, quick facts, schedule, roster, player profiles, coaching staff, last season in review, series history with this year's opponents, the record book's top fives, championships, year by year, head coaches, All-Conference honors) and a page offering it as a PDF or to read online (`/media-guide/<season>`). It's made by `scripts/sitegen/media_guide.py` with `media_guide_book.html` and `static/media-guide.css`, from the same data as the rest of the site, for whatever season `current_season.json` names.

What the data doesn't have comes from `overrides/media_guide.json` (its `_help` line says how to fill it in). Until a piece is filled in, the guide shows a dashed **To add** box in its place, and the build log lists what's missing. Headshots and the team photo come from `photos.csv`, like the rest of the site.

The PDF is printed by `scripts/media_guide_pdf.py` with Google Chrome, as part of `./build.sh` on a computer. It's reprinted only when the guide changed, saved in `overrides/media_guide/` and committed with the data; the live site serves that copy (Vercel's build has no Chrome, so it can't print one). The pages are laid out in Python so the contents can give page numbers; open the online version to check a layout change: a page whose content runs past its bottom edge gets a red outline, and the PDF script warns when the page counts don't match.

## Game film
**Automatic:** every 3 hours, GitHub checks the YouTube channel for new videos (`.github/workflows/film.yml`). It matches them to games by the date and opponent in the title, for example *Bangor vs Necedah - February 10, 2026*, and republishes the site. It only adds film and never removes any. To check right away: GitHub → Actions → *Add new YouTube game film* → **Run workflow**.

**Priority on a game page:** YouTube film plays right on the page. Until a game has YouTube film, its Hudl game recap (`overrides/hudl_video.csv`, either link style) plays there instead, in Hudl's own embeddable player, which may show an ad first. Hudl full-game replays are always a button (most need a paid Hudl pass). Once a game has YouTube film, the Hudl links drop to buttons under "Also on Hudl". Hudl's terms don't allow automated checking, so Hudl links are added by hand (or on the admin page).

**By hand:** matches are saved in `overrides/game_film.csv`. Anything uncertain goes to `data/film_review.csv`, including a new video for a game that already has film; check those on the admin page's *To review* tab. To fix, swap or add one, edit `game_film.csv` and set `matched_by` to `manual`. Manual rows are never overwritten. To re-match the whole channel:
```
.venv/bin/python scripts/match_film.py "https://www.youtube.com/channel/UCMQOY87AZs0Hl4VQc61JTKg"
```

## Local news stories
**Automatic:** every 3 hours from November through March, GitHub checks WKBT News 8, WXOW 19 and the La Crosse Tribune for stories about Bangor boys basketball (`.github/workflows/stories.yml`). It links a story to a game when the headline mentions Bangor, the story names the opponent within a few days of a game against them, and the story gives the final score or says "boys". Girls stories are skipped. A station's highlight video is linked when the same station already has a confirmed boys story on that game. "Play of the Week" features go on the player's page. It only adds stories and never removes any. To check right away: GitHub → Actions → *Add new local news stories* → **Run workflow**.

**Where they show:** a "Game coverage" section on the game page, a *News* link on the season schedule and home page, and an "In the news" section on player pages (features, plus game stories whose headline names the player). Tribune articles are marked "may need a subscription".

**GX3 Media photo galleries** (gx3media.smugmug.com): SmugMug doesn't allow automated crawling, so the gallery list is kept by hand in `overrides/gx3_galleries.csv` (season, gallery title as GX3 names it, link). 99 galleries from 2009-10 to 2025-26 are in it. After adding new ones, run:
```
.venv/bin/python scripts/match_gx3.py
```
It places each gallery by the date in its title, or by opponent + home/away + season (and late-season games for playoff galleries), adds it to `news_stories.csv`, and lists any it can't place. GX3 has one whole-season gallery for 2007-08 and 2008-09 (`BaHSBBB0708`, `BaHSBBB0809` in the Bangor school folders), which aren't linked to single games. Galleries show in a game's coverage list as "Photo gallery". Any other outlet's gallery can be added straight to `news_stories.csv` with `kind` set to `photos`.

**By hand:** stories are saved in `overrides/news_stories.csv`. Uncertain ones go to `data/stories_review.csv` with the reason; check those on the admin page's *To review* tab. To add or fix one, add a row to `news_stories.csv` (`game_date` and `opponent` for a game story, or `player` for a feature) and set `matched_by` to `manual`. To search past seasons again:
```
.venv/bin/python scripts/match_stories.py --all
```

## Corrections form
The footer on every page can show a "Spot an error, or have an old photo, program or clipping to share?" link to a Google Form. It stays hidden until the form exists.
1. Create a Google Form (forms.google.com) with questions like *Your name*, *Email (optional)*, *Page*, *What should be fixed or added?* and a file upload for photos.
2. Click **Send**, choose the link icon and copy the link into `corrections_form_url` in `overrides/site.json`.
3. Optional: so the form fills in the page the visitor came from, open the form's ⋮ menu → **Get pre-filled link**, type anything in the *Page* question, click **Get link**, and copy the number after `entry.` into `corrections_page_field`.
4. Commit the change. The next build adds the link to every page. Answers collect in the form's Responses tab (or a linked Google Sheet).

## Web address, link previews and search
- Page addresses are clean (`/players/hayden-massman`). Old `.html` links redirect automatically.
- Each page has a link preview (title, description and image) for texts and social posts. Game, player, season, coach and opponent pages get their own preview image (the score, career stats, record and so on), drawn during the build by `scripts/share_images.py` in the site's fonts (`site-src/fonts`). The list pages (home, seasons, history, honors, records, leaders, players, classes, opponents, film and the gaps list) get one too, with a few headline numbers (`page_share()` in `scripts/sitegen/render.py`). Only the 404, admin and sheet-check pages use the logo; a test checks that every other page has its own image. There's also a `sitemap.xml` and `robots.txt` for Google.
- The site lives at **https://www.bangorboysbasketball.com** (the bare `bangorboysbasketball.com` redirects to it; the old `bangor-basketball.vercel.app` address still works). These links use the site's production address, which Vercel supplies at build time, so changing the primary domain in Vercel (Project → Settings → Domains) needs no code change: the next build uses it everywhere. The fallback for local builds is in `scripts/sitegen/common.py`; the game-night refresh reads the `SITE_URL` Actions variable in GitHub. Calendar event IDs keep the old vercel.app host on purpose (`calendar_feed.py`). After a switch, submit `https://<your-domain>/sitemap.xml` in Google Search Console.
- **Browser caching** (`vercel.json`). Pages themselves are always checked for updates. Files in `static/` are kept by visitors' browsers so repeat visits load faster:
  - `site.css`, `site.js`, `search-index.js`, `on-this-day.js`, `admin-edit.js` and the share images: a year. Every link to them ends in `?v=` and the build ID (or the image's own version), so a rebuild changes the link and browsers fetch the new copy. **A new link to one of these files must carry the same `?v=`**, or visitors could keep an old copy for a year.
  - Fonts and `static/img/` (logo, icons): 30 days. If you replace one, give the new file a new name, or some visitors will see the old one for up to a month.
  - Photos: a day, since a photo added by hand can reuse a file name.

## Data downloads
Each build writes CSV files of the data to `/downloads/`: every game, player season totals, box scores, career totals and the record book, plus each season's results and player stats. They're linked from the Seasons page (*Download the data*), each season page, the Record Book and the Career Leaders page. A blank means the stat wasn't recorded.

## Fonts
The site serves its own fonts (`site-src/static/fonts/`), so pages don't load anything from Google. They're compressed, Latin-only copies of `site-src/fonts/Inter.ttf` and `Oswald.ttf`, which the share-image drawing still uses. To remake them after changing a font, run the `fontTools` subsetter (`pip install fonttools brotli`) with the weights the CSS uses: Inter 400–700 and Oswald 500–700.

## Visitor stats
Vercel Web Analytics counts page views without cookies. To turn it on: in Vercel, open the project → **Analytics** → **Enable**. Then set `vercel_analytics` to `true` in `overrides/site.json` and commit. The counter is added only on Vercel, never to local builds.

## Broken-link check
After each build, `scripts/check_links.py` follows every link inside the site and lists any that point to a missing page, file or `#section`. In the Vercel build it only reports (in the build log), so a broken link never stops a score update. The **Check site links** GitHub workflow (`.github/workflows/check.yml`) builds the site on every push and fails if any link is broken, so GitHub shows a red X on the commit and emails you. To check on your computer after a build: `.venv/bin/python scripts/check_links.py`.

## Rebuild locally
```
./build.sh
```

Drawing the link-preview images is most of the build's time, so each one is cached in `node_modules/.cache/share-images/` (the folder Vercel keeps between builds) and only redrawn when its text, `share_images.py`, the fonts or the logo change. The build prints how many it reused, and `/static/share/cache.json` on the site shows the same for the last deploy. To redraw everything, delete that folder or run with `SHARE_CACHE=0`.

## Tests
After a build, run:
```
.venv/bin/python -m unittest discover -s tests
node --test "tests/*.test.js"
```
The Python tests check the small helpers (names, dates, links, Wisconsin time), the hand-kept files in `overrides/` (the columns the admin page writes, valid seasons, dates and links, every listed photo's file is there), each typed-in season's game scores against its record, its stat sheet's team points and games, and the record book's points per game (`tests/test_season_scores.py`; a known difference the sources can't settle is listed there with why), and the built site (every game and season has a page, the structured data parses, unlisted pages stay out of the sitemap). The Node tests run the admin page's server side against a fake GitHub seeded with the real `overrides/` files: adding, editing, removing and undoing, bad input, and a change made while another commit lands. GitHub runs both after every push, with the link check (*Check site links* under Actions), and emails you if one fails. A failing test never stops Vercel from publishing.

The build is meant to give the same pages every time from the same data, so a commit's diff shows only what really changed.
