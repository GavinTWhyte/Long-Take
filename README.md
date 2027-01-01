# The Long Take

527 films and series on one timeline that re-ranks to your taste.

Open the site: https://gavintwhyte.github.io/Long-Take/

- **The timeline** gives every title a bar, from 1924 to 2026. Drag along it, or tap a decade to zoom in. Arcs show what a title led to and what fed it.
- **All, Films or Series** switches the whole site at once, and Hide seen clears what you have watched.
- **For you** has moods, the essentials, trails from the easy title to the strange one, and twelve picks for the week.
- **List** holds what you want to watch, and can be shared.
- **Map** shows how the titles connect.
- **All titles** has the filters.
- **Books** is a shelf from Homer to now, scored the same way, with the films and series that came from them.
- **Verdicts** keeps your scores, and puts new films on trial.

Your list, scores and notes are stored only in your browser.

## What to trust

Rankings come from the Sight and Sound polls, the New York Times, the Guardian, BBC Culture and MUBI members. Most casts, running times and awards have not been checked yet. The verdicts and the links between films are opinions, written by Claude, an AI that has read about these titles and not watched them.

Every title with enough evidence has one score out of 100, worked out in [rating.py](rating.py). Named critics lead: their polls, yearly lists and reviews. Awards, Metacritic and IMDb count for less, and averages alone never make a score. Rotten Tomatoes is not used. The page shows the workings. Critics' and audience scores also stay visible on their own, with source and date. Scores from [OMDb](https://www.omdbapi.com/) are used under CC BY-NC 4.0. This site is not connected to any of them.

Drawings are original. The typeface is Archivo, under the SIL Open Font License.

Spotted a mistake or a missing title? Open an issue.

The page is built from `src/` with `python3 build.py` and tested with `python3 check.py`. New titles are added on the 1st and 15th of each month, following [REFRESH.md](REFRESH.md).
