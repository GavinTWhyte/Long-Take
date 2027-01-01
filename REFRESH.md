# Fortnightly refresh

The page is built from `src/`. Never edit `index.html` by hand.

## Each run

1. **New titles, about 5 to 12.** Look for films and series released or premiered since the last commit, plus notable ones arriving in Irish cinemas or on Irish streaming. Use current critics' lists, festival awards and reviews. Range across countries and languages, include documentaries and series, and do not add a title just because it is heavily marketed. Fewer good ones beats a full quota.
2. **Where to watch, about 20 titles.** Take titles with no `wa`, starting with the best ranked and the newest, and also re-check a few with the oldest `d`. Use a page that shows Irish availability. A UK or US listing is not evidence for Ireland. If nothing confirms it, leave the title alone.
3. **Corrections.** Update titles whose text is now wrong: a premise written before release, a new major award, a year or running time you can confirm. Do not rewrite verdicts for style.
4. **Critics.** This is what the score rests on, so give it time.
   - Each new title, and up to five older ones from the last two years with thin evidence, gets two to four entries under `reviews` in `src/critics.json`. Use named critics at independent or trusted outlets: The Guardian, The Irish Times, Sight and Sound, RogerEbert.com, The New Yorker, NPR, Little White Lies, Film Comment, Reverse Shot, MUBI Notebook, Cahiers du cinéma, Cineuropa, Time Out. Look for a critic from the film's own country. Include the best argument against it when there is one.
   - `say` is one or two sentences in our own words, and only what that page supports. Never copy a line. `s` and `of` are the stars as printed; use 0 and 0 when the critic gives none, and never convert a mood into a number. `u` is the review itself.
   - In November and December add the new yearly lists from Cahiers du cinéma, Film Comment, The Irish Times and Sight and Sound. `full` is true only when every place was read, because the page says who left a film out.
   - Rotten Tomatoes is not used anywhere, by choice. Do not add it back.
   - Metacritic and IMDb figures are filled by the GitHub job in `.github/workflows/scores.yml` after a push. They count for less, and cannot make a score alone. Never write a key in a file, a commit or a message.
5. **Books, three to five.** Add to `src/books.json`: prizewinners, the source of a film or series just added (name it in `fm`), or a strong new book. `gu` and `nt` are ranks in the Guardian 2026 and New York Times 2024 lists, 0 if absent. Optional ranks: `ba` El País 2019, `it` Irish Times best Irish fiction 2025, `ga` Irish Times best books in Irish 2026, `se` Semana novels in Spanish 2007, `lm` Le Monde 1999; `pe` is `["poll name", rank]` for a Peruvian poll. Copy every rank from the published list, never from memory. Each run, prefer at least one book that is Irish, Spanish or Latin American, or in translation. `bm` is Book Marks counts: rave, positive, mixed, pan. `free` is 1 only for books on Project Gutenberg. `h` uses the mood codes that `build.py` checks.
6. `python3 build.py`, then `python3 check.py`. Look at `/tmp/long-take-390.png` and `/tmp/long-take-1200.png`. Fix problems, and never weaken a check to get past it.
7. Commit with a message naming what was added, and push to `main`. The site updates by itself.

If a check still fails, push nothing and say what failed.

## A title, one line of `src/titles.json`

| Field | Meaning |
|---|---|
| `t` `y` `d` `c` `g` | title, year, directors or creators, countries, genre (one that `build.py` lists) |
| `m` `k` `a` | minutes (0 if not confirmed, or a series), `Film` or `Series`, up to four actors |
| `w` | awards, reusing the exact names already in the file |
| `h` | themes: `wo` women on their own terms, `fo` form and filmmaking, `dr` dreams and puzzles, `ap` awful people, `lo` love, `fa` family, `em` empire and power, `me` memory and history, `ch` childhood, `mo` work and money |
| `st` | 1 easy to 5 strange or demanding |
| `v` `x` | one or two short sentences with a point of view; a warning, or empty |
| `r` `mu` `tv` `ny` | rank in the Sight and Sound, MUBI, BBC and New York Times polls. 0 unless seen on the poll itself |
| `yr` `gt` | `[[year, rank]]` in the critics' film list, and in the Guardian's TV list |
| `o` | a drawing named in `src/glyphs.json`, something seen in that title |
| `wa` | `{"s": [services], "f": 1 if free, "r": 1 if it can be rented, "d": "29 Nov 2026"}`. `d` is the day it was checked; empty means likely, not checked |

Averages live in `src/scores.json`: `mc` Metacritic, `im` IMDb, `iv` IMDb votes, `src` and `d` where and when they were read. Critics and audience are stored separately. `rating.py` combines them with polls and awards into the one score, so never type that score by hand. Run `python3 rating.py` after changing data and read the league table: if the order looks silly, find out why before pushing.

When there is no OMDb key, published lists of Metacritic scores are a fair source for new titles. Put the list and its date in `src` and `d`.
 Letterboxd is left out because its terms could not be confirmed.

If a title can only be rented on IFI@Home, add `"rs": "IFI@Home"` to its `wa`; otherwise the page says Apple TV or Amazon.

Leave `n` out of a new title; the build sets it. Never remove a title.

Give every new title one to three links in `src/links.json`: `[title, title, reason]`. The reason says in one plain line what the two share, and must be true.

## Voice

Plain words, short sentences, dry. The critic has not watched the films, so a verdict on a new one describes the premise or reports what reviewers say, and never claims to have seen it. Write everything fresh: no copied review or synopsis text. No spoilers. No private details about anyone.
